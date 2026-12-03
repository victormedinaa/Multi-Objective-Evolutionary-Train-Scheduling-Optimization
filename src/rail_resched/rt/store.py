"""Crash-safe on-disk storage of snapshots, checkpoint and gap log."""

import gzip
import json
import logging
import os
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path

LOGGER = logging.getLogger(__name__)
SNAPSHOT_SUFFIX = ".pb.gz"
TEMP_SUFFIX = ".tmp"


@dataclass(frozen=True)
class Checkpoint:
    """State needed to resume after a stop.

    Attributes
    ----------
    last_feed_timestamp
        Header timestamp of the newest stored snapshot.
    last_ok_poll_at
        Local POSIX time of the newest successful poll, stored or duplicate.
    """

    last_feed_timestamp: int
    last_ok_poll_at: float


@dataclass(frozen=True)
class Gap:
    """A time range without a successful poll.

    Attributes
    ----------
    start
        Local POSIX time of the last successful poll before the gap.
    end
        Local POSIX time of the first successful poll after it.
    reason
        Tag of the last failure seen, or ``not_running`` if the process was down.
    failed_polls
        Failed polls inside the range.
    """

    start: float
    end: float
    reason: str
    failed_polls: int


def atomic_write(path: Path, payload: bytes) -> None:
    """Write ``payload`` to ``path`` so readers see the old or the new content only."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(path.name + TEMP_SUFFIX)
    with temp.open("wb") as handle:
        handle.write(payload)
        handle.flush()
        os.fsync(handle.fileno())
    temp.replace(path)


class SnapshotStore:
    """Directory layout ``snapshots/<date>/<timestamp>.pb.gz`` plus ``checkpoint.json``."""

    def __init__(self, root: Path) -> None:
        self.root = root
        self.snapshots_dir = root / "snapshots"
        self.checkpoint_path = root / "checkpoint.json"
        self.gaps_path = root / "gaps.jsonl"
        self.summary_path = root / "summary.json"

    def open(self) -> None:
        """Create the directory tree and delete temp files left by a crash."""
        self.snapshots_dir.mkdir(parents=True, exist_ok=True)
        for leftover in self.root.rglob(f"*{TEMP_SUFFIX}"):
            LOGGER.warning("removing incomplete write %s", leftover)
            leftover.unlink()

    def snapshot_path(self, feed_timestamp: int) -> Path:
        """Return the path for the snapshot with this header timestamp."""
        moment = datetime.fromtimestamp(feed_timestamp, tz=UTC)
        name = moment.strftime("%Y%m%dT%H%M%SZ") + SNAPSHOT_SUFFIX
        return self.snapshots_dir / moment.strftime("%Y-%m-%d") / name

    def has_snapshot(self, feed_timestamp: int) -> bool:
        """Return whether this snapshot is already stored."""
        return self.snapshot_path(feed_timestamp).exists()

    def save_snapshot(self, feed_timestamp: int, body: bytes) -> Path:
        """Store the compressed body atomically and return its path."""
        path = self.snapshot_path(feed_timestamp)
        atomic_write(path, gzip.compress(body, mtime=0))
        return path

    def iter_snapshots(self) -> list[Path]:
        """Return stored snapshot paths in chronological order."""
        return sorted(self.snapshots_dir.glob(f"*/*{SNAPSHOT_SUFFIX}"))

    def load_checkpoint(self) -> Checkpoint | None:
        """Return the saved checkpoint, or ``None`` on a first run.

        Raises
        ------
        ValueError
            If the checkpoint file exists but is unreadable.
        """
        if not self.checkpoint_path.exists():
            return None
        try:
            return Checkpoint(**json.loads(self.checkpoint_path.read_text(encoding="utf-8")))
        except (json.JSONDecodeError, TypeError) as error:
            raise ValueError(f"corrupt checkpoint {self.checkpoint_path}: {error}") from error

    def save_checkpoint(self, checkpoint: Checkpoint) -> None:
        """Replace the checkpoint atomically."""
        payload = json.dumps(asdict(checkpoint), sort_keys=True).encode("utf-8")
        atomic_write(self.checkpoint_path, payload)

    def append_gap(self, gap: Gap) -> None:
        """Append one gap record to the gap log."""
        self.gaps_path.parent.mkdir(parents=True, exist_ok=True)
        with self.gaps_path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(asdict(gap), sort_keys=True) + "\n")
            handle.flush()
            os.fsync(handle.fileno())

    def read_gaps(self) -> list[Gap]:
        """Return all logged gaps."""
        if not self.gaps_path.exists():
            return []
        lines = self.gaps_path.read_text(encoding="utf-8").splitlines()
        return [Gap(**json.loads(line)) for line in lines if line]
