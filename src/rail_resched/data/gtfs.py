"""Read one corridor of a static GTFS feed (zip archive or directory).

Renfe pads fields with spaces, so every key and value is stripped. Times must be whole
minutes, which the model relies on for integer objectives.
"""

import csv
import io
import itertools
import logging
import math
import zipfile
from collections import Counter, defaultdict
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import date
from pathlib import Path

from rail_resched.problem.instance import Station

LOGGER = logging.getLogger(__name__)
WEEKDAYS = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")
EARTH_RADIUS_KM = 6371.0
MINUTES_PER_HOUR = 60


class GtfsError(ValueError):
    """Raised when the feed lacks data the corridor needs or has non-minute times."""


@dataclass(frozen=True)
class Trip:
    """One scheduled train: times in minutes after midnight, one entry per corridor station."""

    trip_id: str
    arrival: tuple[int, ...]
    departure: tuple[int, ...]


@dataclass(frozen=True)
class Corridor:
    """All trips of one route on one service date that follow the corridor's stop pattern."""

    route_id: str
    service_date: date
    stations: tuple[Station, ...]
    trips: tuple[Trip, ...]


def iter_rows(feed: Path, table: str) -> Iterator[dict[str, str]]:
    """Yield the stripped rows of ``table`` (for example ``trips.txt``).

    Raises
    ------
    FileNotFoundError
        If ``feed`` or the table does not exist.
    """
    with _open_table(feed, table) as handle:
        for row in csv.DictReader(handle):
            yield {key.strip(): (value or "").strip() for key, value in row.items()}


@contextmanager
def _open_table(feed: Path, table: str) -> Iterator[io.TextIOWrapper]:
    if feed.is_dir():
        path = feed / table
        if not path.is_file():
            raise FileNotFoundError(f"{table} not found in {feed}")
        with path.open(encoding="utf-8-sig", newline="") as handle:
            yield handle
        return
    if not feed.is_file():
        raise FileNotFoundError(f"GTFS feed not found: {feed}")
    with zipfile.ZipFile(feed) as archive:
        if table not in archive.namelist():
            raise FileNotFoundError(f"{table} not found in {feed}")
        with io.TextIOWrapper(archive.open(table), encoding="utf-8-sig", newline="") as handle:
            yield handle


def active_services(feed: Path, service_date: date) -> frozenset[str]:
    """Return the ``service_id`` values running on ``service_date`` according to calendar.txt."""
    stamp = service_date.strftime("%Y%m%d")
    weekday = WEEKDAYS[service_date.weekday()]
    return frozenset(
        row["service_id"]
        for row in iter_rows(feed, "calendar.txt")
        if row["start_date"] <= stamp <= row["end_date"] and row[weekday] == "1"
    )


def to_minutes(clock: str) -> int:
    """Convert ``HH:MM:SS`` (hours may exceed 23) to minutes after midnight.

    Raises
    ------
    GtfsError
        If the seconds field is not zero.
    """
    hours, minutes, seconds = (int(part) for part in clock.split(":"))
    if seconds:
        raise GtfsError(f"time {clock} is not a whole minute")
    return hours * MINUTES_PER_HOUR + minutes


def load_corridor(feed: Path, route_id: str, service_date: date) -> Corridor:
    """Load every trip of ``route_id`` running on ``service_date``.

    Trips that do not follow the most common stop sequence are dropped and counted in the log.

    Raises
    ------
    GtfsError
        If no trip of the route runs on that date.
    """
    services = active_services(feed, service_date)
    trip_ids = {
        row["trip_id"]
        for row in iter_rows(feed, "trips.txt")
        if row["route_id"] == route_id and row["service_id"] in services
    }
    if not trip_ids:
        raise GtfsError(f"no trips of route {route_id} run on {service_date}")
    stop_times = _stop_times(feed, trip_ids)
    patterns = {trip: tuple(row["stop_id"] for row in rows) for trip, rows in stop_times.items()}
    pattern, count = Counter(patterns.values()).most_common(1)[0]
    if count < len(patterns):
        LOGGER.warning("dropped %d trips with another stop pattern", len(patterns) - count)
    trips = sorted(
        (_trip(trip, rows) for trip, rows in stop_times.items() if patterns[trip] == pattern),
        key=lambda trip: (trip.departure[0], trip.trip_id),
    )
    return Corridor(route_id, service_date, _stations(feed, pattern), tuple(trips))


def _stop_times(feed: Path, trip_ids: set[str]) -> dict[str, list[dict[str, str]]]:
    rows: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in iter_rows(feed, "stop_times.txt"):
        if row["trip_id"] in trip_ids:
            rows[row["trip_id"]].append(row)
    return {
        trip: sorted(trip_rows, key=lambda row: int(row["stop_sequence"]))
        for trip, trip_rows in rows.items()
    }


def _trip(trip_id: str, rows: list[dict[str, str]]) -> Trip:
    return Trip(
        trip_id,
        tuple(to_minutes(row["arrival_time"]) for row in rows),
        tuple(to_minutes(row["departure_time"]) for row in rows),
    )


def _stations(feed: Path, pattern: tuple[str, ...]) -> tuple[Station, ...]:
    stops = {row["stop_id"]: row for row in iter_rows(feed, "stops.txt")}
    missing = [stop for stop in pattern if stop not in stops]
    if missing:
        raise GtfsError(f"stops missing from stops.txt: {missing}")
    coordinates = [(float(stops[s]["stop_lat"]), float(stops[s]["stop_lon"])) for s in pattern]
    km = [0.0]
    for previous, current in itertools.pairwise(coordinates):
        km.append(km[-1] + haversine_km(previous, current))
    return tuple(
        Station(stop, stops[stop]["stop_name"], round(distance, 3))
        for stop, distance in zip(pattern, km, strict=True)
    )


def haversine_km(a: tuple[float, float], b: tuple[float, float]) -> float:
    """Great-circle distance in kilometres between two (latitude, longitude) points in degrees."""
    lat1, lon1, lat2, lon2 = (math.radians(value) for value in (*a, *b))
    term = (
        math.sin((lat2 - lat1) / 2) ** 2
        + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2
    )
    return 2 * EARTH_RADIUS_KM * math.asin(math.sqrt(term))
