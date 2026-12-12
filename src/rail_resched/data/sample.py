"""Cut one route on one service date out of a static GTFS feed, keeping lines verbatim.

Lines are copied byte for byte (Renfe's padding included) so that the sample is an extract of
the published files rather than a transformation of them.
"""

import csv
import io
import json
import zipfile
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import asdict
from datetime import date
from pathlib import Path

from rail_resched.data.fetch import read_record, record_path
from rail_resched.data.gtfs import active_services, iter_rows

SOURCE_FILE = "SOURCE.json"


def slice_feed(feed: Path, route_id: str, service_date: date, out_dir: Path) -> dict[str, int]:
    """Write the GTFS tables needed for ``route_id`` on ``service_date`` to ``out_dir``.

    If ``feed`` has a provenance record from :func:`rail_resched.data.fetch.fetch_gtfs`, it is
    copied to ``out_dir/SOURCE.json`` together with the route and date.

    Returns
    -------
    dict
        Number of data rows written per table.
    """
    services = active_services(feed, service_date)
    trips = {
        row["trip_id"]: row["service_id"]
        for row in iter_rows(feed, "trips.txt")
        if row["route_id"] == route_id and row["service_id"] in services
    }
    service_ids = set(trips.values())
    stops = {row["stop_id"] for row in iter_rows(feed, "stop_times.txt") if row["trip_id"] in trips}
    keep: dict[str, Callable[[dict[str, str]], bool]] = {
        "agency.txt": lambda row: True,
        "routes.txt": lambda row: row["route_id"] == route_id,
        "calendar.txt": lambda row: row["service_id"] in service_ids,
        "trips.txt": lambda row: row["trip_id"] in trips,
        "stop_times.txt": lambda row: row["trip_id"] in trips,
        "stops.txt": lambda row: row["stop_id"] in stops,
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    counts = {table: _copy_rows(feed, table, out_dir / table, rule) for table, rule in keep.items()}
    _write_source(feed, route_id, service_date, out_dir)
    return counts


def _copy_rows(
    feed: Path, table: str, destination: Path, keep: Callable[[dict[str, str]], bool]
) -> int:
    written = 0
    with _raw_lines(feed, table) as lines, destination.open("w", encoding="utf-8") as out:
        header = next(lines)
        names = [name.strip() for name in next(csv.reader([header]))]
        out.write(header)
        for line in lines:
            values = next(csv.reader([line]), [])
            row = {name: value.strip() for name, value in zip(names, values, strict=False)}
            if values and keep(row):
                out.write(line)
                written += 1
    return written


@contextmanager
def _raw_lines(feed: Path, table: str) -> Iterator[Iterator[str]]:
    if feed.is_dir():
        with (feed / table).open(encoding="utf-8-sig", newline="") as handle:
            yield iter(handle)
        return
    with (
        zipfile.ZipFile(feed) as archive,
        io.TextIOWrapper(archive.open(table), encoding="utf-8-sig", newline="") as handle,
    ):
        yield iter(handle)


def _write_source(feed: Path, route_id: str, service_date: date, out_dir: Path) -> None:
    source: dict[str, object] = {"route_id": route_id, "service_date": service_date.isoformat()}
    if record_path(feed).is_file():
        source["feed"] = asdict(read_record(record_path(feed)))
    (out_dir / SOURCE_FILE).write_text(json.dumps(source, indent=2) + "\n", encoding="utf-8")
