"""Run-log summary of a collection campaign."""

import csv
import gzip
import io
import json
import zipfile
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path

from google.transit import gtfs_realtime_pb2

from rail_resched.rt.store import SNAPSHOT_SUFFIX, SnapshotStore, atomic_write


@dataclass(frozen=True)
class MatchStats:
    """Agreement between realtime trip ids and a static feed.

    Attributes
    ----------
    realtime_trips
        Distinct trip ids seen in the snapshots.
    matched_trips
        Those that also appear in the static ``trips.txt``.
    match_rate
        ``matched_trips / realtime_trips``, or ``None`` if no trip id was seen.
    """

    realtime_trips: int
    matched_trips: int
    match_rate: float | None


@dataclass(frozen=True)
class CollectionSummary:
    """Snapshot date range, gap totals and optional match statistics."""

    snapshot_count: int
    first_snapshot_utc: str | None
    last_snapshot_utc: str | None
    gap_count: int
    gap_seconds: float
    match: MatchStats | None


def static_trip_ids(gtfs_zip: Path) -> frozenset[str]:
    """Read the ``trip_id`` column of ``trips.txt`` from a GTFS archive.

    Raises
    ------
    FileNotFoundError
        If ``gtfs_zip`` does not exist.
    KeyError
        If the archive has no ``trips.txt``.
    """
    if not gtfs_zip.is_file():
        raise FileNotFoundError(f"static GTFS archive not found: {gtfs_zip}")
    with zipfile.ZipFile(gtfs_zip) as archive, archive.open("trips.txt") as handle:
        reader = csv.DictReader(io.TextIOWrapper(handle, encoding="utf-8-sig"))
        return frozenset(row["trip_id"] for row in reader)


def match_stats(snapshots: list[Path], static_ids: frozenset[str]) -> MatchStats:
    """Compute how many distinct realtime trip ids exist in the static feed."""
    seen: set[str] = set()
    for path in snapshots:
        message = gtfs_realtime_pb2.FeedMessage()
        message.ParseFromString(gzip.decompress(path.read_bytes()))
        seen.update(e.trip_update.trip.trip_id for e in message.entity if e.HasField("trip_update"))
    matched = len(seen & static_ids)
    return MatchStats(len(seen), matched, matched / len(seen) if seen else None)


def _timestamp_of(path: Path) -> str:
    stem = path.name.removesuffix(SNAPSHOT_SUFFIX)
    return datetime.strptime(stem, "%Y%m%dT%H%M%SZ").replace(tzinfo=UTC).isoformat()


def summarize(store: SnapshotStore, static_ids: frozenset[str] | None = None) -> CollectionSummary:
    """Summarise the stored snapshots and gap log, and write ``summary.json``."""
    snapshots = store.iter_snapshots()
    gaps = store.read_gaps()
    summary = CollectionSummary(
        snapshot_count=len(snapshots),
        first_snapshot_utc=_timestamp_of(snapshots[0]) if snapshots else None,
        last_snapshot_utc=_timestamp_of(snapshots[-1]) if snapshots else None,
        gap_count=len(gaps),
        gap_seconds=sum(g.end - g.start for g in gaps),
        match=match_stats(snapshots, static_ids) if static_ids is not None else None,
    )
    payload = json.dumps(asdict(summary), indent=2, sort_keys=True) + "\n"
    atomic_write(store.summary_path, payload.encode("utf-8"))
    return summary
