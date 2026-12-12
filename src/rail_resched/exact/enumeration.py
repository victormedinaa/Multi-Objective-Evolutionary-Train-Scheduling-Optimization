"""Exact front by enumerating every cancellation set and every order of the running trains.

The number of distinct decisions is ``sum_k C(n, k) k!`` (109,601 for eight trains), so this is
a cross-check for small instances only.
"""

import itertools
from collections.abc import Iterator
from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from rail_resched.pareto import unique_front
from rail_resched.problem.instance import Instance
from rail_resched.problem.objectives import evaluate

CHUNK_ROWS = 20_000
MAX_TRAINS = 9


@dataclass(frozen=True, eq=False)
class Front:
    """A set of non-dominated points with one decision per point.

    Attributes
    ----------
    objectives
        Shape ``(u, 3)``, sorted lexicographically.
    order
        Shape ``(u, n)``, dispatch order.
    cancelled
        Shape ``(u, n)``, indexed by train.
    """

    objectives: NDArray[np.int64]
    order: NDArray[np.int64]
    cancelled: NDArray[np.bool_]


def enumerate_front(instance: Instance) -> Front:
    """Evaluate every distinct decision and return the exact front.

    Raises
    ------
    ValueError
        If the instance has more than ``MAX_TRAINS`` trains.
    """
    n = instance.n_trains
    if n > MAX_TRAINS:
        raise ValueError(f"enumeration is limited to {MAX_TRAINS} trains, instance has {n}")
    objectives, orders, flags = [], [], []
    for order, cancelled in _decision_chunks(n):
        points = evaluate(instance, order, cancelled)
        _, index = unique_front(points)
        objectives.append(points[index])
        orders.append(order[index])
        flags.append(cancelled[index])
    all_points = np.vstack(objectives)
    front, index = unique_front(all_points)
    return Front(front, np.vstack(orders)[index], np.vstack(flags)[index])


def _decision_chunks(n: int) -> Iterator[tuple[NDArray[np.int64], NDArray[np.bool_]]]:
    for mask in range(2**n):
        order, cancelled = _decisions_for_subset(n, mask)
        for start in range(0, len(order), CHUNK_ROWS):
            stop = start + CHUNK_ROWS
            yield order[start:stop], cancelled[start:stop]


def _decisions_for_subset(n: int, mask: int) -> tuple[NDArray[np.int64], NDArray[np.bool_]]:
    cancelled_trains = [t for t in range(n) if mask >> t & 1]
    running = [t for t in range(n) if not mask >> t & 1]
    permutations = list(itertools.permutations(running))
    order = np.empty((len(permutations), n), dtype=np.int64)
    order[:, : len(running)] = np.array(permutations, dtype=np.int64).reshape(
        len(permutations), len(running)
    )
    order[:, len(running) :] = cancelled_trains
    cancelled = np.zeros((len(permutations), n), dtype=bool)
    cancelled[:, cancelled_trains] = True
    return order, cancelled
