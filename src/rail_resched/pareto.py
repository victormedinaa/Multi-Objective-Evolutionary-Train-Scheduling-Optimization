"""Pareto dominance utilities for minimisation."""

import numpy as np
from numpy.typing import NDArray

BLOCK_ROWS = 512


def dominates(
    a: NDArray[np.floating] | NDArray[np.integer], b: NDArray[np.floating] | NDArray[np.integer]
) -> bool:
    """Return whether point ``a`` Pareto-dominates point ``b`` (minimisation)."""
    return bool((a <= b).all() and (a < b).any())


def non_dominated_mask(points: NDArray[np.number]) -> NDArray[np.bool_]:
    """Mask of the rows of ``points`` (shape ``(m, k)``) that no other row dominates.

    Equal rows do not dominate each other, so duplicates of a non-dominated point all stay.
    """
    keep = np.ones(len(points), dtype=bool)
    for start in range(0, len(points), BLOCK_ROWS):
        block = points[start : start + BLOCK_ROWS, None, :]
        weakly = (points[None] <= block).all(axis=2)
        strictly = (points[None] < block).any(axis=2)
        keep[start : start + BLOCK_ROWS] = ~(weakly & strictly).any(axis=1)
    return keep


def unique_front[T: np.number](points: NDArray[T]) -> tuple[NDArray[T], NDArray[np.intp]]:
    """Distinct non-dominated rows sorted lexicographically, with the index of one source row each.

    Parameters
    ----------
    points
        Shape ``(m, k)``.

    Returns
    -------
    front
        Shape ``(u, k)``.
    index
        Shape ``(u,)``; ``points[index] == front``.
    """
    distinct, first = np.unique(points, axis=0, return_index=True)
    mask = non_dominated_mask(distinct)
    return distinct[mask], first[mask]
