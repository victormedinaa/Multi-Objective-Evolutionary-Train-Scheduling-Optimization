"""Composition root of the collector: wires config, client, store and signals."""

import logging
import signal
import threading
import time
from pathlib import Path
from types import FrameType

from rail_resched.rt.collector import Collector
from rail_resched.rt.config import load_collector_config
from rail_resched.rt.feed import build_client
from rail_resched.rt.store import SnapshotStore
from rail_resched.rt.summary import CollectionSummary, static_trip_ids, summarize

LOGGER = logging.getLogger(__name__)
STOP_SIGNALS = (signal.SIGINT, signal.SIGTERM)


def install_stop_handlers(stop: threading.Event) -> None:
    """Make SIGINT and SIGTERM set ``stop`` instead of killing the process."""

    def request_stop(signum: int, _frame: FrameType | None) -> None:
        LOGGER.info("received %s, finishing the current poll", signal.Signals(signum).name)
        stop.set()

    for signum in STOP_SIGNALS:
        signal.signal(signum, request_stop)


def _log_summary(summary: CollectionSummary) -> None:
    LOGGER.info(
        "snapshots %d, range %s to %s, gaps %d (%.0f s), match %s",
        summary.snapshot_count,
        summary.first_snapshot_utc,
        summary.last_snapshot_utc,
        summary.gap_count,
        summary.gap_seconds,
        summary.match,
    )


def run_collector(config_path: Path, max_polls: int | None) -> int:
    """Poll until SIGINT, SIGTERM or ``max_polls``; write ``summary.json`` on exit."""
    config = load_collector_config(config_path)
    store = SnapshotStore(config.out_dir)
    store.open()
    stop = threading.Event()
    install_stop_handlers(stop)
    with build_client(config) as client:
        collector = Collector(config, client, store, time.time, stop.wait)
        LOGGER.info(
            "collecting %s every %.0f s into %s",
            config.feed_url,
            config.poll_interval_s,
            store.root,
        )
        collector.run(max_polls)
    _log_summary(summarize(store))
    return 0


def run_summary(config_path: Path, static_gtfs: Path | None) -> int:
    """Write ``summary.json`` for stored snapshots, with a match rate if a static feed is given."""
    config = load_collector_config(config_path)
    store = SnapshotStore(config.out_dir)
    store.open()
    ids = static_trip_ids(static_gtfs) if static_gtfs is not None else None
    _log_summary(summarize(store, ids))
    return 0
