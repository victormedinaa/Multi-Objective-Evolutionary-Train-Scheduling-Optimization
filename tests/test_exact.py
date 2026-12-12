import numpy as np
import pytest
from hypothesis import HealthCheck, given, settings

from factories import conflict_instance, instances
from rail_resched.exact import milp
from rail_resched.exact.enumeration import enumerate_front
from rail_resched.exact.epsilon import epsilon_constraint_front
from rail_resched.problem.objectives import evaluate


def test_milp_front_equals_hand_computed_front():
    exact = epsilon_constraint_front(conflict_instance(), time_limit_s=30.0)
    assert exact.proven
    assert exact.milp_matches_simulator
    assert exact.front.objectives.tolist() == [[30, 1, 0], [46, 0, 1], [78, 0, 0]]


def test_milp_solutions_replay_to_the_same_objectives():
    exact = epsilon_constraint_front(conflict_instance(), time_limit_s=30.0)
    front = exact.front
    np.testing.assert_array_equal(
        evaluate(conflict_instance(), front.order, front.cancelled), front.objectives
    )


@settings(max_examples=25, deadline=None, suppress_health_check=[HealthCheck.too_slow])
@given(instances())
def test_milp_and_enumeration_agree_on_random_instances(instance):
    exact = epsilon_constraint_front(instance, time_limit_s=30.0)
    assert exact.proven
    assert exact.milp_matches_simulator
    np.testing.assert_array_equal(exact.front.objectives, enumerate_front(instance).objectives)


def test_missing_highspy_points_to_the_extra(monkeypatch):
    def fail(name: str) -> None:
        raise ImportError(name)

    monkeypatch.setattr(milp, "import_module", fail)
    with pytest.raises(milp.MissingSolverError, match="uv sync --extra exact"):
        milp.load_highspy()
