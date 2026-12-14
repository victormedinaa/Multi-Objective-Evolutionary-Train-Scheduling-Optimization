"""Evaluations an algorithm needs before its archive holds the whole exact front.

When every algorithm ends a run with the full front, the final-front indicators tie; the time
to get there still separates them. A run that never recovers the front within its budget is
right-censored, and a quantile that depends on a censored run is reported as infinite.
"""

import math
from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

NEVER = math.inf


def first_recovery(
    history: Sequence[tuple[int, NDArray[np.float64]]], front: NDArray[np.float64]
) -> int | None:
    """Evaluation count of the first checkpoint whose archive contains every front point.

    Parameters
    ----------
    history
        ``(evaluations, archive)`` checkpoints in increasing order; ``archive`` has shape
        ``(m, k)``.
    front
        Exact front, shape ``(p, k)``. Points match on equal objective vectors.

    Returns
    -------
    int or None
        The checkpoint's evaluation count, an upper bound on the true count at the checkpoint
        spacing; ``None`` if no checkpoint contains the whole front.
    """
    wanted = {tuple(point) for point in front.tolist()}
    for evaluations, archive in history:
        if wanted <= {tuple(point) for point in archive.tolist()}:
            return evaluations
    return None


def censored_quantile(values: Sequence[int | None], q: float) -> float:
    """Linearly interpolated quantile (numpy's default) with ``None`` sorted last as infinite.

    Returns :data:`NEVER` when the interpolation touches a censored value, so the quantile is
    only finite if enough runs recovered the front for it to be known.

    Raises
    ------
    ValueError
        If ``values`` is empty or ``q`` is outside ``[0, 1]``.
    """
    if not values or not 0.0 <= q <= 1.0:
        raise ValueError("need at least one value and 0 <= q <= 1")
    ordered = sorted(NEVER if v is None else float(v) for v in values)
    position = (len(ordered) - 1) * q
    low, high = math.floor(position), math.ceil(position)
    if math.isinf(ordered[high]):
        return NEVER
    return ordered[low] + (position - low) * (ordered[high] - ordered[low])


@dataclass(frozen=True)
class RecoverySummary:
    """Median and quartiles of the recovery evaluations of several runs, and the misses."""

    runs: int
    never: int
    median: float
    q1: float
    q3: float


def summarise_recovery(values: Sequence[int | None]) -> RecoverySummary:
    """Summarise one cell; ``None`` marks a run that never recovered the front."""
    return RecoverySummary(
        runs=len(values),
        never=sum(v is None for v in values),
        median=censored_quantile(values, 0.5),
        q1=censored_quantile(values, 0.25),
        q3=censored_quantile(values, 0.75),
    )
