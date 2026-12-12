"""The rescheduling instance as a batch-evaluated optimisation problem.

A genome holds ``2n`` integers: the dispatch order, then one cancellation bit per train.
Every genome decodes to a feasible timetable, so the constraint violation is always zero.
"""

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from rail_resched.moea.protocols import Evaluation
from rail_resched.problem.instance import Instance
from rail_resched.problem.objectives import evaluate

GENOME_RANK = 2


@dataclass(frozen=True)
class Decisions:
    """Dispatch orders, shape ``(P, n)``, and cancellation flags by train, shape ``(P, n)``."""

    order: NDArray[np.int64]
    cancelled: NDArray[np.bool_]


def split_genomes(genomes: NDArray[np.generic], n: int) -> Decisions:
    """Split genomes of shape ``(P, 2n)`` into orders and flags.

    Raises
    ------
    ValueError
        If the width is not ``2n`` or an order row is not a permutation.
    """
    values = np.asarray(genomes, dtype=np.int64)
    if values.ndim != GENOME_RANK or values.shape[1] != 2 * n:
        raise ValueError(f"genomes must have shape (P, {2 * n}), got {values.shape}")
    order = values[:, :n]
    if not (np.sort(order, axis=1) == np.arange(n)).all():
        raise ValueError("the first n genes of every genome must be a permutation of 0..n-1")
    return Decisions(order, values[:, n:].astype(bool))


def join_decisions(decisions: Decisions) -> NDArray[np.int64]:
    """Inverse of :func:`split_genomes`."""
    return np.hstack([decisions.order, decisions.cancelled.astype(np.int64)])


@dataclass(frozen=True)
class ReschedulingProblem:
    """Evaluate genomes on one instance."""

    instance: Instance

    def evaluate(self, genomes: NDArray[np.generic]) -> Evaluation:
        """Objectives ``(f1, f2, f3)`` as floats, shape ``(P, 3)``."""
        decisions = split_genomes(genomes, self.instance.n_trains)
        objectives = evaluate(self.instance, decisions.order, decisions.cancelled)
        return Evaluation(objectives.astype(np.float64), np.zeros(len(objectives)))
