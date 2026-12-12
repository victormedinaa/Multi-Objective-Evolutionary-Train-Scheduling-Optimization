"""Disruption-rescheduling instances and their JSON form.

An instance is one direction of one corridor: stations ``0..S`` joined by sections ``1..S``
(section ``k`` runs from station ``k-1`` to station ``k``), ``n`` trains in their planned order,
the assumed infrastructure parameters and one or more disruptions. All times are integer
minutes after midnight of the service day, unless ``source["time_unit_s"]`` names a shorter
unit (headway sensitivity instances, :mod:`rail_resched.data.sensitivity`); fields ending in
``_min`` then hold that unit. See ``docs/model.md`` for the formal model.
"""

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np
from numpy.typing import NDArray

IntArray = NDArray[np.int64]
FORMAT_VERSION = 1
MIN_STATIONS = 2


class InstanceError(ValueError):
    """Raised when instance data is inconsistent."""


@dataclass(frozen=True)
class Station:
    """A stop on the corridor.

    Attributes
    ----------
    stop_id
        GTFS ``stop_id``.
    name
        GTFS ``stop_name``.
    km
        Cumulative straight-line distance from the origin in kilometres.
    """

    stop_id: str
    name: str
    km: float


@dataclass(frozen=True)
class Infrastructure:
    """Infrastructure parameters that the GTFS feed does not contain.

    Attributes
    ----------
    headway_min
        Minimum separation in minutes between consecutive trains at every departure and arrival.
    terminal_platforms
        Platforms at the destination terminal available to these trains.
    turnaround_min
        Minutes a train occupies a terminal platform after it arrives.
    """

    headway_min: int
    terminal_platforms: int
    turnaround_min: int


@dataclass(frozen=True)
class PrimaryDelay:
    """A train that cannot leave the origin before its scheduled departure plus ``minutes``."""

    train: int
    minutes: int


@dataclass(frozen=True)
class Blockage:
    """Section ``section`` cannot be occupied during ``[start_min, end_min)``."""

    section: int
    start_min: int
    end_min: int


@dataclass(frozen=True, eq=False)
class Instance:
    """A rescheduling instance.

    Attributes
    ----------
    name
        Identifier, also the file stem.
    stations
        ``S + 1`` stations from origin to destination terminal.
    trip_ids
        GTFS ``trip_id`` of each train, in planned order.
    scheduled_arrival, scheduled_departure
        Shape ``(n, S + 1)``. Column 0 of the arrival and column ``S`` of the departure repeat
        the origin departure and the terminal arrival.
    weights
        Shape ``(n, S)``, non-negative integers. Passengers alighting at stations ``1..S``.
    cancellation_penalty_min
        Shape ``(n,)``. Extra minutes each passenger of a cancelled train waits.
    infrastructure
        Assumed infrastructure parameters.
    delays, blockages
        The disruption.
    source
        Provenance strings (feed, date, route, scenario parameters).
    """

    name: str
    stations: tuple[Station, ...]
    trip_ids: tuple[str, ...]
    scheduled_arrival: IntArray
    scheduled_departure: IntArray
    weights: IntArray
    cancellation_penalty_min: IntArray
    infrastructure: Infrastructure
    delays: tuple[PrimaryDelay, ...] = ()
    blockages: tuple[Blockage, ...] = ()
    source: dict[str, str] = field(default_factory=dict)

    def __post_init__(self) -> None:
        _validate(self)

    @property
    def n_trains(self) -> int:
        """Number of trains ``n``."""
        return len(self.trip_ids)

    @property
    def n_sections(self) -> int:
        """Number of sections ``S``."""
        return len(self.stations) - 1

    @property
    def min_run(self) -> IntArray:
        """Shape ``(n, S)``. Minimum running time per section, equal to the scheduled one."""
        return self.scheduled_arrival[:, 1:] - self.scheduled_departure[:, :-1]

    @property
    def min_dwell(self) -> IntArray:
        """Shape ``(n, S + 1)``. Minimum dwell, equal to the scheduled one (zero at the ends)."""
        return self.scheduled_departure - self.scheduled_arrival

    @property
    def earliest_departure(self) -> IntArray:
        """Shape ``(n, S + 1)``. Scheduled departures plus primary delays at the origin."""
        earliest = self.scheduled_departure.copy()
        for delay in self.delays:
            earliest[delay.train, 0] += delay.minutes
        return earliest

    @property
    def max_kendall(self) -> int:
        """Largest possible number of reordered pairs, ``n (n - 1) / 2``."""
        return self.n_trains * (self.n_trains - 1) // 2


def _validate(instance: Instance) -> None:
    n, columns = instance.n_trains, len(instance.stations)
    if n < 1 or columns < MIN_STATIONS:
        raise InstanceError("an instance needs at least one train and two stations")
    for label, array, shape in (
        ("scheduled_arrival", instance.scheduled_arrival, (n, columns)),
        ("scheduled_departure", instance.scheduled_departure, (n, columns)),
        ("weights", instance.weights, (n, columns - 1)),
        ("cancellation_penalty_min", instance.cancellation_penalty_min, (n,)),
    ):
        if array.shape != shape:
            raise InstanceError(f"{label} has shape {array.shape}, expected {shape}")
    if (instance.min_run <= 0).any() or (instance.min_dwell < 0).any():
        raise InstanceError("running times must be positive and dwell times non-negative")
    if (np.diff(instance.scheduled_departure[:, 0]) < 0).any():
        raise InstanceError("trains must be listed in planned order of origin departure")
    if (instance.weights < 0).any() or (instance.cancellation_penalty_min <= 0).any():
        raise InstanceError("weights must be non-negative and cancellation penalties positive")
    _validate_disruptions(instance)


def _validate_disruptions(instance: Instance) -> None:
    for delay in instance.delays:
        if not 0 <= delay.train < instance.n_trains or delay.minutes <= 0:
            raise InstanceError(f"invalid primary delay {delay}")
    for blockage in instance.blockages:
        if not 1 <= blockage.section <= instance.n_sections:
            raise InstanceError(f"blockage section {blockage.section} out of range")
        if blockage.end_min <= blockage.start_min:
            raise InstanceError(f"blockage {blockage} has non-positive duration")
    infra = instance.infrastructure
    if infra.headway_min < 0 or infra.terminal_platforms < 1 or infra.turnaround_min < 0:
        raise InstanceError(f"invalid infrastructure parameters {infra}")


def instance_to_dict(instance: Instance) -> dict[str, Any]:
    """Convert an instance to plain JSON-compatible types."""
    return {
        "format_version": FORMAT_VERSION,
        "name": instance.name,
        "source": instance.source,
        "infrastructure": vars(instance.infrastructure),
        "stations": [vars(station) for station in instance.stations],
        "trains": [
            {
                "trip_id": trip_id,
                "scheduled_arrival": instance.scheduled_arrival[i].tolist(),
                "scheduled_departure": instance.scheduled_departure[i].tolist(),
                "weights": instance.weights[i].tolist(),
                "cancellation_penalty_min": int(instance.cancellation_penalty_min[i]),
            }
            for i, trip_id in enumerate(instance.trip_ids)
        ],
        "delays": [vars(delay) for delay in instance.delays],
        "blockages": [vars(blockage) for blockage in instance.blockages],
    }


def instance_from_dict(payload: dict[str, Any]) -> Instance:
    """Build an instance from :func:`instance_to_dict` output.

    Raises
    ------
    InstanceError
        If the format version is unknown or the data is inconsistent.
    """
    if payload.get("format_version") != FORMAT_VERSION:
        raise InstanceError(f"unsupported instance format {payload.get('format_version')}")
    trains = payload["trains"]

    def column(key: str) -> IntArray:
        return np.array([train[key] for train in trains], dtype=np.int64)

    return Instance(
        name=payload["name"],
        stations=tuple(Station(**station) for station in payload["stations"]),
        trip_ids=tuple(train["trip_id"] for train in trains),
        scheduled_arrival=column("scheduled_arrival"),
        scheduled_departure=column("scheduled_departure"),
        weights=column("weights"),
        cancellation_penalty_min=column("cancellation_penalty_min"),
        infrastructure=Infrastructure(**payload["infrastructure"]),
        delays=tuple(PrimaryDelay(**delay) for delay in payload["delays"]),
        blockages=tuple(Blockage(**blockage) for blockage in payload["blockages"]),
        source=dict(payload["source"]),
    )


def save_instance(instance: Instance, path: Path) -> None:
    """Write an instance as indented JSON."""
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(instance_to_dict(instance), indent=1)
    path.write_text(text + "\n", encoding="utf-8")


def load_instance(path: Path) -> Instance:
    """Read an instance written by :func:`save_instance`.

    Raises
    ------
    FileNotFoundError
        If ``path`` does not exist.
    InstanceError
        If the content is not a valid instance.
    """
    if not path.is_file():
        raise FileNotFoundError(f"instance file not found: {path}")
    return instance_from_dict(json.loads(path.read_text(encoding="utf-8")))
