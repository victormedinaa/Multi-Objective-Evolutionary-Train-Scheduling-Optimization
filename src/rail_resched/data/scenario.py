"""Seeded generator of parametric disruption instances on one GTFS corridor.

Each instance takes ``n`` consecutive trains of the corridor and one disruption. Even-numbered
instances of a size (01, 03, ...) carry a primary delay, odd-numbered ones a blockage. The
delayed train is uniform over the first half of the window and its delay uniform over
``delay_minutes``. The blocked section is uniform over all sections, its duration uniform over
``blockage_minutes`` and its start uniform over ``blockage_start_spread_min`` minutes after the
first train's scheduled departure into that section. A draw is kept only if, under the planned
order, at least ``min_delayed_trains`` trains reach the terminal late; otherwise the window and
disruption are drawn again from the same stream. The benchmark is therefore conditioned on
disruptions that need a decision. Every value is an assumed scenario parameter, not an observed
delay.
"""

from dataclasses import dataclass, replace
from datetime import date
from enum import StrEnum
from pathlib import Path
from typing import Literal

import numpy as np
import yaml
from pydantic import BaseModel, ConfigDict, Field

from rail_resched.data.gtfs import Corridor, load_corridor
from rail_resched.problem.instance import (
    Blockage,
    Infrastructure,
    Instance,
    InstanceError,
    PrimaryDelay,
)
from rail_resched.problem.objectives import evaluate
from rail_resched.problem.simulator import simulate

MINUTES_PER_DAY = 1440
MAX_DRAWS = 1000
SizeLabel = Literal["small", "medium", "large"]


class DisruptionKind(StrEnum):
    """Kind of disruption injected into an instance."""

    DELAY = "delay"
    BLOCKAGE = "blockage"


class _Frozen(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class InfrastructureConfig(_Frozen):
    """Assumed infrastructure values; see :class:`rail_resched.problem.instance.Infrastructure`."""

    headway_min: int = Field(ge=0)
    terminal_platforms: int = Field(ge=1)
    turnaround_min: int = Field(ge=0)


class SizeConfig(_Frozen):
    """Number of instances of one size and trains per instance."""

    count: int = Field(gt=0)
    trains: int = Field(gt=1)


class InstanceSetConfig(_Frozen):
    """Everything that determines a benchmark instance set."""

    gtfs: Path
    route_id: str
    service_date: date
    seed: int = Field(ge=0)
    infrastructure: InfrastructureConfig
    delay_minutes: list[int] = Field(min_length=1)
    blockage_minutes: list[int] = Field(min_length=1)
    blockage_start_spread_min: int = Field(ge=0)
    min_delayed_trains: int = Field(ge=1)
    weights: Literal["uniform"]
    sizes: dict[SizeLabel, SizeConfig]


def load_instance_set_config(path: Path) -> InstanceSetConfig:
    """Read and validate an instance-set YAML file.

    Raises
    ------
    FileNotFoundError
        If ``path`` does not exist.
    pydantic.ValidationError
        If the content does not match :class:`InstanceSetConfig`.
    """
    if not path.is_file():
        raise FileNotFoundError(f"instance-set config not found: {path}")
    return InstanceSetConfig.model_validate(yaml.safe_load(path.read_text(encoding="utf-8")))


def next_service_gaps(corridor: Corridor) -> list[int]:
    """Minutes from each train's origin departure to the next train's, wrapping to the next day.

    This is the cancellation penalty: passengers of a cancelled train wait for the next one.
    """
    departures = [trip.departure[0] for trip in corridor.trips]
    following = [*departures[1:], departures[0] + MINUTES_PER_DAY]
    return [later - earlier for earlier, later in zip(departures, following, strict=True)]


@dataclass(frozen=True)
class _SetContext:
    corridor: Corridor
    config: InstanceSetConfig
    source: dict[str, str]


@dataclass(frozen=True)
class _Window:
    name: str
    first: int
    trains: int


def build_instance_set(config: InstanceSetConfig, source: dict[str, str]) -> list[Instance]:
    """Generate every instance of the set, in size order then index order.

    Raises
    ------
    InstanceError
        If a size asks for more trains than the corridor has, or the assumed infrastructure makes
        the undisrupted timetable late.
    """
    corridor = load_corridor(config.gtfs, config.route_id, config.service_date)
    context = _SetContext(corridor, config, source)
    instances = []
    for size_index, (label, size) in enumerate(config.sizes.items()):
        if size.trains > len(corridor.trips):
            raise InstanceError(f"{label} needs {size.trains} trains, corridor has fewer")
        for index in range(size.count):
            rng = np.random.default_rng([config.seed, size_index, index])
            kind = DisruptionKind.DELAY if index % 2 == 0 else DisruptionKind.BLOCKAGE
            name = f"{label}_{index + 1:02d}"
            instances.append(_draw_until_disruptive(context, name, size.trains, kind, rng))
    return instances


def _draw_until_disruptive(
    context: _SetContext, name: str, trains: int, kind: DisruptionKind, rng: np.random.Generator
) -> Instance:
    for _ in range(MAX_DRAWS):
        first = int(rng.integers(0, len(context.corridor.trips) - trains + 1))
        instance = _draw(context, _Window(name, first, trains), kind, rng)
        if late_trains_under_plan(instance) >= context.config.min_delayed_trains:
            return instance
    raise InstanceError(f"{name}: no disruptive draw in {MAX_DRAWS} attempts")


def late_trains_under_plan(instance: Instance) -> int:
    """Number of trains that reach the terminal late if the planned order is kept."""
    n = instance.n_trains
    planned = np.arange(n, dtype=np.int64)[None]
    timetable = simulate(instance, planned, np.zeros((1, n), dtype=bool))
    return int((timetable.arrival[0, :, -1] > instance.scheduled_arrival[:, -1]).sum())


def _draw(
    context: _SetContext, window: _Window, kind: DisruptionKind, rng: np.random.Generator
) -> Instance:
    nominal = _window_instance(context, window)
    _check_nominal_is_on_time(nominal)
    config = context.config
    if kind is DisruptionKind.DELAY:
        train = int(rng.integers(0, (window.trains + 1) // 2))
        delay = PrimaryDelay(train, int(rng.choice(config.delay_minutes)))
        return _disrupted(nominal, kind, delay.minutes, delays=(delay,))
    section = int(rng.integers(1, nominal.n_sections + 1))
    duration = int(rng.choice(config.blockage_minutes))
    offset = int(rng.integers(0, config.blockage_start_spread_min + 1))
    start = int(nominal.scheduled_departure[0, section - 1]) + offset
    blockage = Blockage(section, start, start + duration)
    return _disrupted(nominal, kind, duration, blockages=(blockage,))


def _window_instance(context: _SetContext, window: _Window) -> Instance:
    corridor, config = context.corridor, context.config
    trips = corridor.trips[window.first : window.first + window.trains]
    gaps = next_service_gaps(corridor)[window.first : window.first + window.trains]
    return Instance(
        name=window.name,
        stations=corridor.stations,
        trip_ids=tuple(trip.trip_id for trip in trips),
        scheduled_arrival=np.array([trip.arrival for trip in trips], dtype=np.int64),
        scheduled_departure=np.array([trip.departure for trip in trips], dtype=np.int64),
        weights=np.ones((window.trains, len(corridor.stations) - 1), dtype=np.int64),
        cancellation_penalty_min=np.array(gaps, dtype=np.int64),
        infrastructure=Infrastructure(**config.infrastructure.model_dump()),
        source={
            **context.source,
            "route_id": corridor.route_id,
            "service_date": corridor.service_date.isoformat(),
            "seed": str(config.seed),
            "weights": config.weights,
            "assumed": "infrastructure, disruption and passenger weights",
        },
    )


def _check_nominal_is_on_time(instance: Instance) -> None:
    n = instance.n_trains
    planned = np.arange(n, dtype=np.int64)[None]
    if evaluate(instance, planned, np.zeros((1, n), dtype=bool)).any():
        raise InstanceError(
            f"{instance.name}: the undisrupted timetable is late under the assumed infrastructure"
        )


def _disrupted(
    nominal: Instance,
    kind: DisruptionKind,
    magnitude: int,
    delays: tuple[PrimaryDelay, ...] = (),
    blockages: tuple[Blockage, ...] = (),
) -> Instance:
    source = {**nominal.source, "disruption": kind.value, "magnitude_min": str(magnitude)}
    return replace(nominal, delays=delays, blockages=blockages, source=source)
