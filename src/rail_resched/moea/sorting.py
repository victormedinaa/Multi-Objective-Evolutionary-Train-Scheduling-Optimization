"""Fast non-dominated sorting with Deb's constrained domination, and crowding distance.

Deb et al. (2002), Sections III-A, III-B and VI. A feasible solution dominates an infeasible
one, the smaller violation wins between two infeasible ones, and Pareto dominance decides
between two feasible ones.
"""

import numpy as np
from numpy.typing import NDArray

BOUNDARY_SOLUTIONS = 2


def domination_matrix(
    objectives: NDArray[np.float64], violation: NDArray[np.float64]
) -> NDArray[np.bool_]:
    """``D[i, j]`` is ``True`` when solution ``i`` constrained-dominates solution ``j``.

    Parameters
    ----------
    objectives
        Shape ``(P, m)``.
    violation
        Shape ``(P,)``.
    """
    left, right = objectives[:, None, :], objectives[None, :, :]
    pareto = (left <= right).all(axis=2) & (left < right).any(axis=2)
    feasible = violation <= 0
    both_feasible = feasible[:, None] & feasible[None, :]
    return np.where(both_feasible, pareto, violation[:, None] < violation[None, :])


def non_dominated_ranks(
    objectives: NDArray[np.float64], violation: NDArray[np.float64]
) -> NDArray[np.int64]:
    """Front index of each solution, 0 for the first front, shape ``(P,)``."""
    dominates = domination_matrix(objectives, violation)
    dominated_by = dominates.sum(axis=0)
    ranks = np.full(len(objectives), -1, dtype=np.int64)
    current = np.flatnonzero(dominated_by == 0)
    rank = 0
    while current.size:
        ranks[current] = rank
        dominated_by = dominated_by - dominates[current].sum(axis=0)
        dominated_by[ranks >= 0] = -1
        current = np.flatnonzero(dominated_by == 0)
        rank += 1
    return ranks


def crowding_distance(objectives: NDArray[np.float64]) -> NDArray[np.float64]:
    """Crowding distance within one front, shape ``(P,)``.

    The two extreme solutions of every objective get infinite distance. An objective with zero
    range adds nothing to the interior solutions.
    """
    size, n_objectives = objectives.shape
    distance = np.zeros(size)
    if size <= BOUNDARY_SOLUTIONS:
        return np.full(size, np.inf)
    for k in range(n_objectives):
        order = np.argsort(objectives[:, k], kind="stable")
        values = objectives[order, k]
        span = values[-1] - values[0]
        distance[order[[0, -1]]] = np.inf
        if span > 0:
            distance[order[1:-1]] += (values[2:] - values[:-2]) / span
    return distance
