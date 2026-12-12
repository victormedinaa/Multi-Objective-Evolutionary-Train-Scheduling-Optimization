"""Dispatching rules: each returns one decision and costs one evaluation."""

import numpy as np
from numpy.typing import NDArray

from rail_resched.problem.instance import Instance
from rail_resched.problem.rescheduling import Decisions, join_decisions
from rail_resched.solvers.archive import ArchivingProblem
from rail_resched.solvers.settings import SearchSettings


def planned_order(instance: Instance) -> NDArray[np.int64]:
    """The published order."""
    return np.arange(instance.n_trains, dtype=np.int64)


def ready_order(instance: Instance) -> NDArray[np.int64]:
    """Order by earliest possible origin departure; the planned order breaks ties."""
    return np.argsort(instance.earliest_departure[:, 0], kind="stable").astype(np.int64)


def rule_genomes(instance: Instance) -> tuple[tuple[int, ...], ...]:
    """Genomes of both rules with no cancellations, without duplicates."""
    genomes = []
    for order in (planned_order(instance), ready_order(instance)):
        genome = tuple(order.tolist()) + (0,) * instance.n_trains
        if genome not in genomes:
            genomes.append(genome)
    return tuple(genomes)


def first_come_first_served(
    instance: Instance,
    archive: ArchivingProblem,
    settings: SearchSettings,
    rng: np.random.Generator,
) -> None:
    """Keep the planned order and run every train: the do-nothing reference."""
    _evaluate_single(instance, archive, planned_order(instance))


def earliest_ready_first(
    instance: Instance,
    archive: ArchivingProblem,
    settings: SearchSettings,
    rng: np.random.Generator,
) -> None:
    """Dispatch by earliest possible origin departure (planned order breaks ties), cancel nothing.

    A late train therefore lets every train that is ready before it go first.
    """
    _evaluate_single(instance, archive, ready_order(instance))


def _evaluate_single(
    instance: Instance, archive: ArchivingProblem, order: NDArray[np.int64]
) -> None:
    decisions = Decisions(order[None], np.zeros((1, instance.n_trains), dtype=bool))
    archive.evaluate(join_decisions(decisions))
