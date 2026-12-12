"""pymoo NSGA-II and NSGA-III driven through the same sampling and operators.

pymoo 0.6.2 ships no PMX, so the adapter wraps :class:`PermutationFlagsVariation`: sampling,
recombination and mutation are identical to the own NSGA-II. pymoo's own probabilities are set
to 1 so the wrapped operators apply theirs, and duplicate elimination is off, as in the own
implementation. Only selection and survival differ.
"""

from typing import Any

import numpy as np
from pymoo.algorithms.moo.nsga2 import NSGA2
from pymoo.algorithms.moo.nsga3 import NSGA3
from pymoo.core.crossover import Crossover
from pymoo.core.mutation import Mutation
from pymoo.core.problem import Problem
from pymoo.core.sampling import Sampling
from pymoo.optimize import minimize
from pymoo.util.ref_dirs import get_reference_directions

from rail_resched.moea.permutation_variation import PermutationFlagsVariation
from rail_resched.problem.instance import Instance
from rail_resched.problem.objectives import N_OBJECTIVES
from rail_resched.solvers.archive import ArchivingProblem
from rail_resched.solvers.search import build_variation
from rail_resched.solvers.settings import SearchSettings

SEED_BOUND = 2**31 - 1


class _PymooProblem(Problem):  # type: ignore[misc]
    def __init__(self, archive: ArchivingProblem, n: int) -> None:
        super().__init__(n_var=2 * n, n_obj=N_OBJECTIVES, xl=0, xu=n - 1, vtype=int)
        self.archive = archive

    def _evaluate(self, x: Any, out: dict[str, Any], *args: Any, **kwargs: Any) -> None:
        out["F"] = self.archive.evaluate(np.asarray(x, dtype=np.int64)).objectives


class _Sampling(Sampling):  # type: ignore[misc]
    def __init__(self, variation: PermutationFlagsVariation) -> None:
        super().__init__()
        self.variation = variation

    def _do(
        self, problem: Any, n_samples: int, *args: Any, random_state: Any = None, **kwargs: Any
    ) -> Any:
        return self.variation.sample(random_state, n_samples)


class _Crossover(Crossover):  # type: ignore[misc]
    def __init__(self, variation: PermutationFlagsVariation) -> None:
        super().__init__(2, 2, prob=1.0)
        self.variation = variation

    def _do(self, problem: Any, x: Any, *args: Any, random_state: Any = None, **kwargs: Any) -> Any:
        _, matings, width = x.shape
        parents = np.empty((2 * matings, width), dtype=np.int64)
        parents[0::2], parents[1::2] = x[0], x[1]
        children = self.variation.recombine(random_state, parents)
        return np.stack([children[0::2], children[1::2]])


class _Mutation(Mutation):  # type: ignore[misc]
    def __init__(self, variation: PermutationFlagsVariation) -> None:
        super().__init__(prob=1.0)
        self.variation = variation

    def _do(self, problem: Any, x: Any, *args: Any, random_state: Any = None, **kwargs: Any) -> Any:
        return self.variation.mutate(random_state, np.asarray(x, dtype=np.int64))


def _operators(instance: Instance, settings: SearchSettings) -> dict[str, Any]:
    variation = build_variation(instance, settings)
    return {
        "pop_size": settings.population_size,
        "sampling": _Sampling(variation),
        "crossover": _Crossover(variation),
        "mutation": _Mutation(variation),
        "eliminate_duplicates": False,
    }


def _run(
    algorithm: Any,
    instance: Instance,
    archive: ArchivingProblem,
    settings: SearchSettings,
    rng: np.random.Generator,
) -> None:
    generations = settings.max_evaluations // settings.population_size
    minimize(
        _PymooProblem(archive, instance.n_trains),
        algorithm,
        ("n_gen", generations),
        seed=int(rng.integers(SEED_BOUND)),
        verbose=False,
    )


def pymoo_nsga2(
    instance: Instance,
    archive: ArchivingProblem,
    settings: SearchSettings,
    rng: np.random.Generator,
) -> None:
    """pymoo's NSGA-II with the shared operators."""
    _run(NSGA2(**_operators(instance, settings)), instance, archive, settings, rng)


def pymoo_nsga3(
    instance: Instance,
    archive: ArchivingProblem,
    settings: SearchSettings,
    rng: np.random.Generator,
) -> None:
    """pymoo's NSGA-III with Das-Dennis directions and the shared operators.

    The number of partitions is the largest whose direction count does not exceed the
    population size.
    """
    partitions = 1
    while (
        len(get_reference_directions("das-dennis", N_OBJECTIVES, n_partitions=partitions + 1))
        <= settings.population_size
    ):
        partitions += 1
    directions = get_reference_directions("das-dennis", N_OBJECTIVES, n_partitions=partitions)
    _run(NSGA3(directions, **_operators(instance, settings)), instance, archive, settings, rng)
