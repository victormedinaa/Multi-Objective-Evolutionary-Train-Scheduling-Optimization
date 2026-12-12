"""Contracts between the optimiser, problems and variation operators."""

from dataclasses import dataclass
from typing import Protocol

import numpy as np
from numpy.typing import NDArray


@dataclass(frozen=True, eq=False)
class Evaluation:
    """Objectives and total constraint violation of a batch.

    Attributes
    ----------
    objectives
        Shape ``(P, m)``, all minimised.
    violation
        Shape ``(P,)``, non-negative; zero means feasible.
    """

    objectives: NDArray[np.float64]
    violation: NDArray[np.float64]


class Problem(Protocol):
    """A batch-evaluated multi-objective problem."""

    def evaluate(self, genomes: NDArray[np.generic]) -> Evaluation:
        """Evaluate genomes of shape ``(P, g)``."""
        ...


class Variation(Protocol):
    """Creates and recombines genomes of one representation."""

    def sample(self, rng: np.random.Generator, size: int) -> NDArray[np.generic]:
        """Return ``size`` random genomes, shape ``(size, g)``."""
        ...

    def offspring(
        self, rng: np.random.Generator, parents: NDArray[np.generic]
    ) -> NDArray[np.generic]:
        """Return one child per parent; rows ``2k`` and ``2k + 1`` are mated, shape ``(2k, g)``."""
        ...
