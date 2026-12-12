"""Independent check of one decoded timetable against every constraint of the model.

The checker works on event lists rather than on the decoder's recurrences, so a bug in the
decoder does not hide itself.
"""

import numpy as np
from numpy.typing import NDArray

from rail_resched.problem.instance import Instance

TOLERANCE_MIN = 1e-9


def violations(
    instance: Instance, arrival: NDArray[np.float64], departure: NDArray[np.float64]
) -> list[str]:
    """List the violated constraints of one timetable.

    Parameters
    ----------
    instance
        The instance the timetable belongs to.
    arrival, departure
        Shape ``(n, S + 1)``, minutes; rows of cancelled trains are ``NaN``.

    Returns
    -------
    list of str
        One message per violation; empty when the timetable is feasible.
    """
    running = np.flatnonzero(~np.isnan(arrival[:, 0]))
    found = _train_violations(instance, arrival, departure, running)
    found += _ordering_violations(instance, arrival, departure, running)
    found += _blockage_violations(instance, arrival, departure, running)
    found += _platform_violations(instance, arrival[running, -1])
    return found


def _train_violations(
    instance: Instance,
    arrival: NDArray[np.float64],
    departure: NDArray[np.float64],
    running: NDArray[np.intp],
) -> list[str]:
    found = []
    earliest = instance.earliest_departure
    for train in running:
        if (departure[train, :-1] < earliest[train, :-1] - TOLERANCE_MIN).any():
            found.append(f"train {train} departs before it may")
        if (
            arrival[train, 1:] - departure[train, :-1] < instance.min_run[train] - TOLERANCE_MIN
        ).any():
            found.append(f"train {train} runs faster than its minimum running time")
        if (departure[train] - arrival[train] < instance.min_dwell[train] - TOLERANCE_MIN).any():
            found.append(f"train {train} dwells less than its minimum dwell")
    return found


def _ordering_violations(
    instance: Instance,
    arrival: NDArray[np.float64],
    departure: NDArray[np.float64],
    running: NDArray[np.intp],
) -> list[str]:
    found = []
    headway = instance.infrastructure.headway_min
    events = [departure[running, 0]]
    for column in range(1, instance.n_sections + 1):
        events += [arrival[running, column], departure[running, column]]
    origin_order = running[np.lexsort(events[::-1])]
    for column in range(instance.n_sections + 1):
        for times, label in ((departure, "departures"), (arrival, "arrivals")):
            gaps = np.diff(times[origin_order, column])
            if (gaps < headway - TOLERANCE_MIN).any():
                found.append(f"{label} at station {column} closer than the headway or overtaking")
    return found


def _blockage_violations(
    instance: Instance,
    arrival: NDArray[np.float64],
    departure: NDArray[np.float64],
    running: NDArray[np.intp],
) -> list[str]:
    found = []
    for blockage in instance.blockages:
        enter = departure[running, blockage.section - 1]
        leave = arrival[running, blockage.section]
        overlaps = (enter < blockage.end_min) & (leave > blockage.start_min)
        found += [
            f"train {t} occupies blocked section {blockage.section}" for t in running[overlaps]
        ]
    return found


def _platform_violations(instance: Instance, terminal_arrival: NDArray[np.float64]) -> list[str]:
    infra = instance.infrastructure
    events = np.sort(terminal_arrival)
    for time in events:
        occupying = (events <= time) & (events + infra.turnaround_min > time)
        if occupying.sum() > infra.terminal_platforms:
            return [f"more than {infra.terminal_platforms} trains at the terminal at {time}"]
    return []
