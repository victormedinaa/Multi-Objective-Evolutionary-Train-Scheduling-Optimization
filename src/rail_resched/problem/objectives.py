"""The three objectives of ``docs/model.md``, all minimised and integer-valued.

``f1`` passenger-weighted delay: for every running train, the weighted sum over stations
``1..S`` of arrival delay; for every cancelled train, its penalty times its total weight.
``f2`` number of cancelled trains. ``f3`` number of pairs of running trains that run in the
opposite order to the planned timetable (Kendall tau distance to the planned order).
"""

import numpy as np
from numpy.typing import NDArray

from rail_resched.problem.instance import Instance
from rail_resched.problem.simulator import BoolArray, IntArray, Timetables, simulate

N_OBJECTIVES = 3
OBJECTIVE_NAMES = ("weighted_delay", "cancelled", "reordered_pairs")


def weighted_delay(instance: Instance, timetables: Timetables, cancelled: BoolArray) -> IntArray:
    """Objective ``f1`` in passenger-minutes, shape ``(P,)``."""
    delay = timetables.arrival[:, :, 1:] - instance.scheduled_arrival[None, :, 1:]
    delay = np.nan_to_num(np.clip(delay, 0.0, None), nan=0.0)
    running_cost = (delay * instance.weights[None]).sum(axis=(1, 2))
    stranded = instance.cancellation_penalty_min * instance.weights.sum(axis=1)
    return np.rint(running_cost + cancelled @ stranded).astype(np.int64)


def reordered_pairs(sequence: IntArray, cancelled: BoolArray) -> IntArray:
    """Objective ``f3``: Kendall tau distance between running trains and the planned order.

    Parameters
    ----------
    sequence
        Shape ``(P, n)``, dispatch order of the trains.
    cancelled
        Shape ``(P, n)``, indexed by train.
    """
    batch, n = sequence.shape
    position = np.empty_like(sequence)
    np.put_along_axis(position, sequence, np.broadcast_to(np.arange(n), (batch, n)), axis=1)
    inverted = position[:, :, None] > position[:, None, :]
    planned_before = np.triu(np.ones((n, n), dtype=bool), k=1)
    running = ~cancelled
    both_run = running[:, :, None] & running[:, None, :]
    return (inverted & planned_before & both_run).sum(axis=(1, 2)).astype(np.int64)


def evaluate(instance: Instance, order: IntArray, cancelled: BoolArray) -> NDArray[np.int64]:
    """Return the objective matrix, shape ``(P, 3)``, for a batch of decisions."""
    timetables = simulate(instance, order, cancelled)
    return np.column_stack(
        [
            weighted_delay(instance, timetables, cancelled),
            cancelled.sum(axis=1).astype(np.int64),
            reordered_pairs(order, cancelled),
        ]
    )
