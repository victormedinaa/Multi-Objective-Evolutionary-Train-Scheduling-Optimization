import json

import numpy as np
import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from factories import conflict_instance, instances, line_instance
from rail_resched.problem.feasibility import violations
from rail_resched.problem.instance import (
    Blockage,
    InstanceError,
    PrimaryDelay,
    instance_from_dict,
    instance_to_dict,
)
from rail_resched.problem.objectives import evaluate
from rail_resched.problem.simulator import simulate


def decisions(n: int, orders: list[list[int]], cancelled: list[list[int]]):
    order = np.array(orders, dtype=np.int64)
    flags = np.zeros((len(orders), n), dtype=bool)
    for row, trains in enumerate(cancelled):
        flags[row, trains] = True
    return order, flags


def test_conflict_instance_has_three_mutually_non_dominated_points():
    order, flags = decisions(3, [[0, 1, 2], [0, 1, 2], [1, 0, 2]], [[], [0], []])
    points = evaluate(conflict_instance(), order, flags)
    assert points.tolist() == [[78, 0, 0], [30, 1, 0], [46, 0, 1]]
    for a in points:
        for b in points:
            assert not ((a <= b).all() and (a < b).any())


def test_cancelling_everything_is_not_free():
    order, flags = decisions(3, [[0, 1, 2]], [[0, 1, 2]])
    assert evaluate(conflict_instance(), order, flags)[0, 0] == 3 * 15 * 2


def test_undisrupted_plan_has_zero_objectives():
    instance = line_instance([0, 10, 20], [5, 5])
    order, flags = decisions(3, [[0, 1, 2]], [[]])
    assert evaluate(instance, order, flags).tolist() == [[0, 0, 0]]


def test_train_waits_for_blockage_to_end():
    instance = line_instance([0], [5, 5], blockages=(Blockage(2, 7, 30),))
    order, flags = decisions(1, [[0]], [[]])
    timetable = simulate(instance, order, flags)
    assert timetable.departure[0, 0].tolist() == [0, 30, 35]
    assert timetable.arrival[0, 0].tolist() == [0, 5, 35]


def test_terminal_platforms_space_arrivals_by_turnaround():
    instance = line_instance([0, 0, 0], [5], headway=0, platforms=2, turnaround=10)
    order, flags = decisions(3, [[0, 1, 2]], [[]])
    assert simulate(instance, order, flags).arrival[0, :, 1].tolist() == [5, 5, 15]


@settings(max_examples=60, deadline=None)
@given(instances(), st.data())
def test_decoded_timetables_satisfy_every_constraint(instance, data):
    n = instance.n_trains
    order = np.array([data.draw(st.permutations(range(n)))], dtype=np.int64)
    flags = np.array([data.draw(st.lists(st.booleans(), min_size=n, max_size=n))])
    timetable = simulate(instance, order, flags)
    assert violations(instance, timetable.arrival[0], timetable.departure[0]) == []


@settings(max_examples=30, deadline=None)
@given(instances(), st.data())
def test_batch_decoding_matches_row_by_row(instance, data):
    n = instance.n_trains
    rows = data.draw(st.integers(1, 4))
    order = np.array([data.draw(st.permutations(range(n))) for _ in range(rows)])
    flags = np.array(
        [data.draw(st.lists(st.booleans(), min_size=n, max_size=n)) for _ in range(rows)]
    )
    batch = evaluate(instance, order, flags)
    single = np.vstack([evaluate(instance, order[[r]], flags[[r]]) for r in range(rows)])
    np.testing.assert_array_equal(batch, single)


def test_checker_detects_headway_violation():
    instance = line_instance([0, 10], [5])
    arrival = np.array([[0.0, 5.0], [1.0, 6.0]])
    assert violations(instance, arrival, arrival)


def test_instance_round_trips_through_json():
    instance = line_instance([0, 10], [5, 7], delays=(PrimaryDelay(1, 5),))
    restored = instance_from_dict(json.loads(json.dumps(instance_to_dict(instance))))
    assert instance_to_dict(restored) == instance_to_dict(instance)


@pytest.mark.parametrize(
    "kwargs",
    [
        {"delays": (PrimaryDelay(5, 10),)},
        {"blockages": (Blockage(3, 0, 10),)},
        {"blockages": (Blockage(1, 10, 10),)},
        {"platforms": 0},
    ],
)
def test_invalid_instances_are_rejected(kwargs):
    with pytest.raises(InstanceError):
        line_instance([0, 10], [5, 5], **kwargs)
