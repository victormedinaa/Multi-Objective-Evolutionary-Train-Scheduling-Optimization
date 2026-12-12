"""Instances with a scaled minimum headway, for the headway sensitivity study.

The model works in integer time units, and a 3 min headway scaled by 0.8 or 1.2 is not a whole
number of minutes. :func:`scale_headway` therefore re-expresses every time of an instance in the
coarsest whole fraction of a minute in which the scaled headway is an integer (12 s for 2.4 and
3.6 min) and records that unit in ``source["time_unit_s"]``. The simulator and the MILP are
linear in time, so :func:`rescale_time` keeps every decision's cancellations and reordered
pairs and multiplies its weighted delay by the number of units per minute. Normalised IGD+ and
the hypervolume ratio are unchanged by that factor. Trains, weights and the disruption are the
original ones, so a comparison across headways is paired.
"""

from dataclasses import replace
from fractions import Fraction

from rail_resched.problem.instance import Blockage, Instance, PrimaryDelay

SECONDS_PER_MINUTE = 60
TIME_UNIT_KEY = "time_unit_s"


class SensitivityError(ValueError):
    """Raised when a headway factor cannot be expressed in whole seconds."""


def rescale_time(instance: Instance, units_per_minute: int) -> Instance:
    """Express every time of a minute-based instance in units of ``1 / units_per_minute`` min.

    Raises
    ------
    SensitivityError
        If the unit is not a whole number of seconds or the instance is already rescaled.
    """
    if units_per_minute < 1 or SECONDS_PER_MINUTE % units_per_minute:
        raise SensitivityError(f"{units_per_minute} units per minute is not whole seconds")
    if TIME_UNIT_KEY in instance.source:
        raise SensitivityError(f"{instance.name} is already expressed in a finer time unit")
    k = units_per_minute
    infra = instance.infrastructure
    return replace(
        instance,
        scheduled_arrival=instance.scheduled_arrival * k,
        scheduled_departure=instance.scheduled_departure * k,
        cancellation_penalty_min=instance.cancellation_penalty_min * k,
        infrastructure=replace(
            infra, headway_min=infra.headway_min * k, turnaround_min=infra.turnaround_min * k
        ),
        delays=tuple(PrimaryDelay(d.train, d.minutes * k) for d in instance.delays),
        blockages=tuple(
            Blockage(b.section, b.start_min * k, b.end_min * k) for b in instance.blockages
        ),
        source={**instance.source, TIME_UNIT_KEY: str(SECONDS_PER_MINUTE // k)},
    )


def scale_headway(instance: Instance, factor: Fraction) -> Instance:
    """Return ``instance`` with its minimum headway multiplied by ``factor``.

    Times switch to the coarsest unit in which the new headway is an integer; with
    ``factor = 1`` the instance keeps minutes and only gains provenance entries.

    Raises
    ------
    SensitivityError
        If ``factor`` is not positive or the new headway is not a whole number of seconds.
    """
    if factor <= 0:
        raise SensitivityError(f"headway factor must be positive, got {factor}")
    headway = Fraction(instance.infrastructure.headway_min) * factor
    rescaled = rescale_time(instance, headway.denominator)
    infra = replace(rescaled.infrastructure, headway_min=headway.numerator)
    source = {**rescaled.source, "headway_factor": str(factor)}
    return replace(rescaled, infrastructure=infra, source=source)
