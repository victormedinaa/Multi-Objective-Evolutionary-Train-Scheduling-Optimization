"""Random search and NSGA-II on the rescheduling problem."""

from dataclasses import replace

import numpy as np

from rail_resched.moea.nsga2 import NSGA2Config, run_nsga2
from rail_resched.moea.permutation_variation import PermutationFlagsVariation
from rail_resched.problem.instance import Instance
from rail_resched.solvers.archive import ArchivingProblem
from rail_resched.solvers.rules import rule_genomes
from rail_resched.solvers.settings import SearchSettings


def build_variation(instance: Instance, settings: SearchSettings) -> PermutationFlagsVariation:
    """Variation operators configured from the shared settings."""
    return PermutationFlagsVariation(
        n=instance.n_trains,
        crossover_probability=settings.crossover_probability,
        inversion_probability=settings.inversion_probability,
        flip_probability=settings.flip_probability,
        cancel_probability=settings.cancel_probability,
        seed_genomes=rule_genomes(instance) if settings.seed_with_rules else (),
    )


def random_search(
    instance: Instance,
    archive: ArchivingProblem,
    settings: SearchSettings,
    rng: np.random.Generator,
) -> None:
    """Sample genomes from the same distribution as the initial populations, in batches.

    With ``seed_with_rules`` only the first batch contains the rule decisions.
    """
    variation = build_variation(instance, settings)
    remaining = settings.max_evaluations
    while remaining > 0:
        batch = min(settings.population_size, remaining)
        archive.evaluate(variation.sample(rng, batch))
        variation = replace(variation, seed_genomes=())
        remaining -= batch


def own_nsga2(
    instance: Instance,
    archive: ArchivingProblem,
    settings: SearchSettings,
    rng: np.random.Generator,
) -> None:
    """NSGA-II from :mod:`rail_resched.moea.nsga2`."""
    config = NSGA2Config(settings.population_size, settings.max_evaluations)
    run_nsga2(archive, build_variation(instance, settings), config, rng)
