"""Decoder from dispatch decisions to the earliest feasible timetable.

The decoder is vectorised over a batch of ``P`` decisions. For a fixed dispatch order and set
of cancelled trains it returns the componentwise earliest times that satisfy every constraint of
``docs/model.md``. Every constraint is a lower bound that is non-decreasing in earlier times, so
these earliest times are optimal for any objective that is non-decreasing in arrival times.
"""

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from rail_resched.problem.instance import Blockage, Instance

FloatArray = NDArray[np.float64]
IntArray = NDArray[np.int64]
BoolArray = NDArray[np.bool_]


@dataclass(frozen=True, eq=False)
class Timetables:
    """Decoded timetables for a batch of decisions.

    Attributes
    ----------
    sequence
        Shape ``(P, n)``. Running trains in dispatch order, followed by the cancelled trains.
    n_running
        Shape ``(P,)``. Number of running trains.
    arrival, departure
        Shape ``(P, n, S + 1)``, indexed by train, in minutes. ``NaN`` for cancelled trains.
    """

    sequence: IntArray
    n_running: IntArray
    arrival: FloatArray
    departure: FloatArray


def running_sequence(order: IntArray, cancelled: BoolArray) -> IntArray:
    """Move cancelled trains to the end of each order and keep the others in order.

    Parameters
    ----------
    order
        Shape ``(P, n)``, each row a permutation of ``0..n-1``.
    cancelled
        Shape ``(P, n)``, indexed by train.
    """
    flags = np.take_along_axis(cancelled, order, axis=1)
    return np.take_along_axis(order, np.argsort(flags, axis=1, kind="stable"), axis=1)


def simulate(instance: Instance, order: IntArray, cancelled: BoolArray) -> Timetables:
    """Compute the earliest feasible timetable of every decision in the batch.

    Parameters
    ----------
    instance
        The disrupted instance.
    order
        Shape ``(P, n)``. Dispatch order at the origin; each row is a permutation.
    cancelled
        Shape ``(P, n)``. ``True`` for cancelled trains, indexed by train.
    """
    batch, n = order.shape
    columns = instance.n_sections + 1
    sequence = running_sequence(order, cancelled)
    n_running = (n - cancelled.sum(axis=1)).astype(np.int64)
    arrival = np.full((batch, n, columns), np.nan)
    departure = np.full((batch, n, columns), np.nan)
    previous = _PreviousTrains(batch, columns, n)
    rows = np.arange(batch)
    for position in range(n):
        train = sequence[:, position]
        active = position < n_running
        arr, dep = _run_train(instance, train, position, previous)
        arrival[rows[active], train[active]] = arr[active]
        departure[rows[active], train[active]] = dep[active]
        previous.record(arr, dep, active, position)
    return Timetables(sequence, n_running, arrival, departure)


class _PreviousTrains:
    """Times of the last running train at every station and all terminal arrivals so far."""

    def __init__(self, batch: int, columns: int, n: int) -> None:
        self.arrival = np.full((batch, columns), -np.inf)
        self.departure = np.full((batch, columns), -np.inf)
        self.terminal_arrivals = np.full((batch, n), -np.inf)

    def record(self, arr: FloatArray, dep: FloatArray, active: BoolArray, position: int) -> None:
        self.arrival = np.where(active[:, None], arr, self.arrival)
        self.departure = np.where(active[:, None], dep, self.departure)
        self.terminal_arrivals[:, position] = np.where(active, arr[:, -1], -np.inf)

    def platform_release(self, position: int, platforms: int, turnaround: float) -> FloatArray:
        """Earliest terminal arrival allowed by the train ``platforms`` positions earlier."""
        if position < platforms:
            return np.full(self.arrival.shape[0], -np.inf)
        return self.terminal_arrivals[:, position - platforms] + turnaround


def _run_train(
    instance: Instance, train: IntArray, position: int, previous: _PreviousTrains
) -> tuple[FloatArray, FloatArray]:
    infra = instance.infrastructure
    headway = float(infra.headway_min)
    sections = instance.n_sections
    earliest = instance.earliest_departure[train].astype(np.float64)
    run = instance.min_run[train].astype(np.float64)
    dwell = instance.min_dwell[train].astype(np.float64)
    arrival = np.empty((len(train), sections + 1))
    departure = np.empty((len(train), sections + 1))
    leave = np.maximum(earliest[:, 0], previous.departure[:, 0] + headway)
    for section in range(1, sections + 1):
        bound = previous.arrival[:, section] + headway
        if section == sections:
            release = previous.platform_release(
                position, infra.terminal_platforms, float(infra.turnaround_min)
            )
            bound = np.maximum(bound, release)
        blockages = _blockages_on(instance.blockages, section)
        leave, arrive = _cross_section(blockages, leave, run[:, section - 1], bound)
        departure[:, section - 1] = leave
        arrival[:, section] = arrive
        if section < sections:
            leave = np.maximum.reduce(
                [
                    arrive + dwell[:, section],
                    earliest[:, section],
                    previous.departure[:, section] + headway,
                ]
            )
    arrival[:, 0] = departure[:, 0]
    departure[:, sections] = arrival[:, sections]
    return arrival, departure


def _cross_section(
    blockages: list[Blockage], leave: FloatArray, run: FloatArray, bound: FloatArray
) -> tuple[FloatArray, FloatArray]:
    """Return the departure into a section and the arrival at its end.

    A train enters a blocked section only if it arrives before the blockage starts; otherwise
    it waits at the previous station until the blockage ends.
    """
    arrive = np.maximum(leave + run, bound)
    for blockage in blockages:
        waits = (arrive > blockage.start_min) & (leave < blockage.end_min)
        leave = np.where(waits, float(blockage.end_min), leave)
        arrive = np.maximum(leave + run, bound)
    return leave, arrive


def _blockages_on(blockages: tuple[Blockage, ...], section: int) -> list[Blockage]:
    return sorted((b for b in blockages if b.section == section), key=lambda b: b.start_min)
