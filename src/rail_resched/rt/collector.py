"""Polling loop with resume, duplicate suppression and gap logging."""

import logging
from collections.abc import Callable
from dataclasses import dataclass
from enum import StrEnum

import httpx

from rail_resched.rt.config import CollectorConfig
from rail_resched.rt.feed import PollError, Snapshot, fetch_snapshot
from rail_resched.rt.store import Checkpoint, Gap, SnapshotStore

LOGGER = logging.getLogger(__name__)
NOT_RUNNING = "not_running"
BACKOFF_EXPONENT_CAP = 6


class PollOutcome(StrEnum):
    """Result of one poll."""

    STORED = "stored"
    DUPLICATE = "duplicate"
    FAILED = "failed"


@dataclass
class PollState:
    """Mutable bookkeeping of the running loop."""

    last_feed_timestamp: int
    last_ok_poll_at: float | None
    failed_polls: int = 0
    last_reason: str = NOT_RUNNING
    consecutive_failures: int = 0


class Collector:
    """Poll a trip-updates feed and store each new snapshot once.

    Parameters
    ----------
    config
        Collector settings.
    client
        HTTP client; injected so tests can mock the transport.
    store
        Storage backend.
    clock
        Returns local POSIX time in seconds.
    wait
        Blocks for the given seconds and returns ``True`` if a stop was requested.
    """

    def __init__(
        self,
        config: CollectorConfig,
        client: httpx.Client,
        store: SnapshotStore,
        clock: Callable[[], float],
        wait: Callable[[float], bool],
    ) -> None:
        self.config = config
        self.client = client
        self.store = store
        self.clock = clock
        self.wait = wait
        checkpoint = store.load_checkpoint()
        self.state = PollState(
            last_feed_timestamp=checkpoint.last_feed_timestamp if checkpoint else 0,
            last_ok_poll_at=checkpoint.last_ok_poll_at if checkpoint else None,
        )

    def poll_once(self) -> PollOutcome:
        """Fetch one snapshot, store it if new, and update gap bookkeeping."""
        now = self.clock()
        try:
            snapshot = fetch_snapshot(self.client, self.config)
            self._check_clock(snapshot, now)
        except PollError as error:
            self._record_failure(error)
            return PollOutcome.FAILED
        self._close_gap(now)
        return self._store(snapshot, now)

    def run(self, max_polls: int | None = None) -> int:
        """Poll until a stop is requested or ``max_polls`` polls were made.

        Returns
        -------
        int
            Number of polls made.
        """
        polls = 0
        while max_polls is None or polls < max_polls:
            started = self.clock()
            self.poll_once()
            polls += 1
            delay = self._next_delay(started)
            if self.wait(delay):
                break
        return polls

    def _check_clock(self, snapshot: Snapshot, now: float) -> None:
        skew = now - snapshot.feed_timestamp
        if abs(skew) > self.config.max_clock_skew_s:
            raise PollError("clock_skew", f"local clock minus feed timestamp is {skew:.0f} s")
        if snapshot.feed_timestamp < self.state.last_feed_timestamp:
            raise PollError(
                "timestamp_regressed",
                f"{snapshot.feed_timestamp} < {self.state.last_feed_timestamp}",
            )

    def _record_failure(self, error: PollError) -> None:
        LOGGER.warning("poll failed: %s", error)
        self.state.failed_polls += 1
        self.state.consecutive_failures += 1
        self.state.last_reason = error.reason

    def _close_gap(self, now: float) -> None:
        previous = self.state.last_ok_poll_at
        if previous is not None and now - previous > self.config.gap_threshold_s:
            gap = Gap(previous, now, self.state.last_reason, self.state.failed_polls)
            self.store.append_gap(gap)
            LOGGER.warning("gap of %.0f s, reason %s", now - previous, gap.reason)
        self.state.failed_polls = 0
        self.state.consecutive_failures = 0
        self.state.last_reason = NOT_RUNNING

    def _store(self, snapshot: Snapshot, now: float) -> PollOutcome:
        outcome = PollOutcome.DUPLICATE
        if not self.store.has_snapshot(snapshot.feed_timestamp):
            self.store.save_snapshot(snapshot.feed_timestamp, snapshot.body)
            outcome = PollOutcome.STORED
            LOGGER.info(
                "stored snapshot %d with %d entities",
                snapshot.feed_timestamp,
                snapshot.entity_count,
            )
        self.state.last_feed_timestamp = max(
            self.state.last_feed_timestamp, snapshot.feed_timestamp
        )
        self.state.last_ok_poll_at = now
        self.store.save_checkpoint(Checkpoint(self.state.last_feed_timestamp, now))
        return outcome

    def _next_delay(self, started: float) -> float:
        interval = self.config.poll_interval_s
        if self.state.consecutive_failures:
            exponent = min(self.state.consecutive_failures, BACKOFF_EXPONENT_CAP)
            return min(interval * 2.0**exponent, self.config.max_backoff_s)
        return max(0.0, interval - (self.clock() - started))
