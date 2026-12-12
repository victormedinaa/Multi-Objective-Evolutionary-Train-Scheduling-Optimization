"""NSGA-II (Deb et al. 2002): elitist (mu + mu) survival by rank and crowding distance."""

from collections.abc import Callable
from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from rail_resched.moea.protocols import Evaluation, Problem, Variation
from rail_resched.moea.sorting import crowding_distance, non_dominated_ranks

Observer = Callable[[int, Evaluation], None]
MIN_POPULATION = 2


@dataclass(frozen=True)
class NSGA2Config:
    """Population size (even) and total evaluation budget, initial population included."""

    population_size: int
    max_evaluations: int

    def __post_init__(self) -> None:
        if self.population_size < MIN_POPULATION or self.population_size % 2:
            raise ValueError("population_size must be an even number of at least 2")
        if self.max_evaluations < self.population_size:
            raise ValueError("max_evaluations must cover the initial population")


@dataclass(frozen=True, eq=False)
class Population:
    """Genomes with their evaluation."""

    genomes: NDArray[np.generic]
    evaluation: Evaluation


def run_nsga2(
    problem: Problem,
    variation: Variation,
    config: NSGA2Config,
    rng: np.random.Generator,
    observer: Observer | None = None,
) -> Population:
    """Evolve until the next generation would exceed the evaluation budget.

    ``observer(evaluations, evaluation)`` is called with the population after initialisation and
    after every generation.
    """
    genomes = variation.sample(rng, config.population_size)
    evaluation = problem.evaluate(genomes)
    evaluations = config.population_size
    _notify(observer, evaluations, evaluation)
    while evaluations + config.population_size <= config.max_evaluations:
        ranks, crowding = _rank_and_crowd(evaluation)
        parents = genomes[_tournament(rng, ranks, crowding, config.population_size)]
        children = variation.offspring(rng, parents)
        child_evaluation = problem.evaluate(children)
        evaluations += len(children)
        genomes, evaluation = _survive(
            np.vstack([genomes, children]),
            _concat(evaluation, child_evaluation),
            config.population_size,
        )
        _notify(observer, evaluations, evaluation)
    return Population(genomes, evaluation)


def _notify(observer: Observer | None, evaluations: int, evaluation: Evaluation) -> None:
    if observer is not None:
        observer(evaluations, evaluation)


def _concat(first: Evaluation, second: Evaluation) -> Evaluation:
    return Evaluation(
        np.vstack([first.objectives, second.objectives]),
        np.concatenate([first.violation, second.violation]),
    )


def _rank_and_crowd(evaluation: Evaluation) -> tuple[NDArray[np.int64], NDArray[np.float64]]:
    ranks = non_dominated_ranks(evaluation.objectives, evaluation.violation)
    crowding = np.zeros(len(ranks))
    for rank in np.unique(ranks):
        members = np.flatnonzero(ranks == rank)
        crowding[members] = crowding_distance(evaluation.objectives[members])
    return ranks, crowding


def _tournament(
    rng: np.random.Generator,
    ranks: NDArray[np.int64],
    crowding: NDArray[np.float64],
    count: int,
) -> NDArray[np.intp]:
    """Binary tournament on the crowded-comparison operator; ties go to the first contender."""
    first = rng.integers(0, len(ranks), count)
    second = rng.integers(0, len(ranks), count)
    second_wins = (ranks[second] < ranks[first]) | (
        (ranks[second] == ranks[first]) & (crowding[second] > crowding[first])
    )
    return np.where(second_wins, second, first)


def _survive(
    genomes: NDArray[np.generic], evaluation: Evaluation, size: int
) -> tuple[NDArray[np.generic], Evaluation]:
    ranks, crowding = _rank_and_crowd(evaluation)
    chosen = np.lexsort((-crowding, ranks))[:size]
    return genomes[chosen], Evaluation(evaluation.objectives[chosen], evaluation.violation[chosen])
