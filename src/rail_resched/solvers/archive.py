"""Non-dominated archive of everything an algorithm evaluates.

Every algorithm is scored on the non-dominated set of all solutions it evaluated, so the
comparison measures search, not each method's survival policy.
"""

from dataclasses import dataclass, field

import numpy as np
from numpy.typing import NDArray

from rail_resched.moea.protocols import Evaluation, Problem
from rail_resched.pareto import unique_front


@dataclass(frozen=True, eq=False)
class Snapshot:
    """Archive objectives after ``evaluations`` evaluations."""

    evaluations: int
    objectives: NDArray[np.float64]


@dataclass(eq=False)
class ArchivingProblem:
    """Wrap a problem, count evaluations and keep the non-dominated archive and its history."""

    problem: Problem
    evaluations: int = 0
    objectives: NDArray[np.float64] = field(default_factory=lambda: np.empty((0, 0)))
    genomes: NDArray[np.int64] = field(default_factory=lambda: np.empty((0, 0), dtype=np.int64))
    history: list[Snapshot] = field(default_factory=list)

    def evaluate(self, genomes: NDArray[np.generic]) -> Evaluation:
        """Evaluate, update the archive and record a snapshot."""
        evaluation = self.problem.evaluate(genomes)
        batch = np.asarray(genomes, dtype=np.int64)
        self.evaluations += len(batch)
        if self.objectives.size:
            candidates = np.vstack([self.objectives, evaluation.objectives])
            pool = np.vstack([self.genomes, batch])
        else:
            candidates, pool = evaluation.objectives, batch
        feasible = np.concatenate([np.zeros(len(self.objectives)), evaluation.violation]) <= 0
        front, index = unique_front(candidates[feasible])
        self.objectives, self.genomes = front, pool[feasible][index]
        self.history.append(Snapshot(self.evaluations, front.copy()))
        return evaluation
