import numpy as np
import pytest

from factories import conflict_instance
from rail_resched.pareto import non_dominated_mask
from rail_resched.problem.rescheduling import ReschedulingProblem
from rail_resched.solvers.archive import ArchivingProblem
from rail_resched.solvers.registry import SOLVERS, get_solver
from rail_resched.solvers.settings import SearchSettings

SETTINGS = SearchSettings(max_evaluations=200, population_size=20)


def solve(name: str, seed: int) -> ArchivingProblem:
    instance = conflict_instance()
    archive = ArchivingProblem(ReschedulingProblem(instance))
    get_solver(name)(instance, archive, SETTINGS, np.random.default_rng(seed))
    return archive


@pytest.mark.parametrize("name", sorted(SOLVERS))
def test_every_solver_respects_the_budget_and_reports_a_front(name):
    archive = solve(name, 0)
    assert 1 <= archive.evaluations <= SETTINGS.max_evaluations
    assert non_dominated_mask(archive.objectives).all()
    assert archive.history[-1].evaluations == archive.evaluations


@pytest.mark.parametrize("name", sorted(SOLVERS))
def test_every_solver_is_reproducible(name):
    np.testing.assert_array_equal(solve(name, 5).objectives, solve(name, 5).objectives)


def test_dispatching_rules_give_the_hand_computed_points():
    assert solve("fcfs", 0).objectives.tolist() == [[78.0, 0.0, 0.0]]
    assert solve("priority", 0).objectives.tolist() == [[46.0, 0.0, 1.0]]


def test_unknown_solver_lists_the_choices():
    with pytest.raises(KeyError, match="nsga2"):
        get_solver("tabu")


@pytest.mark.parametrize("name", ["nsga2", "random", "pymoo_nsga2", "pymoo_nsga3"])
def test_seeding_with_rules_puts_both_rule_points_in_the_archive_history(name):
    instance = conflict_instance()
    archive = ArchivingProblem(ReschedulingProblem(instance))
    settings = SETTINGS.model_copy(update={"seed_with_rules": True})
    get_solver(name)(instance, archive, settings, np.random.default_rng(0))
    first = {tuple(p) for p in archive.history[0].objectives.astype(int).tolist()}
    assert {(78, 0, 0), (46, 0, 1)} <= first
