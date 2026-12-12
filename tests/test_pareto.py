import numpy as np
from hypothesis import given
from hypothesis import strategies as st
from hypothesis.extra.numpy import arrays

from factories import conflict_instance
from rail_resched.exact.enumeration import enumerate_front
from rail_resched.pareto import dominates, non_dominated_mask, unique_front

POINTS = arrays(
    np.int64,
    st.tuples(st.integers(1, 40), st.integers(1, 4)),
    elements=st.integers(0, 6),
)


@given(POINTS)
def test_mask_matches_brute_force(points):
    expected = [not any(dominates(other, p) for other in points) for p in points]
    assert non_dominated_mask(points).tolist() == expected


@given(POINTS)
def test_unique_front_is_distinct_and_mutually_non_dominated(points):
    front, index = unique_front(points)
    np.testing.assert_array_equal(points[index], front)
    assert len({tuple(p) for p in front}) == len(front)
    assert non_dominated_mask(front).all()


def test_enumeration_finds_the_hand_computed_front():
    front = enumerate_front(conflict_instance())
    assert front.objectives.tolist() == [[30, 1, 0], [46, 0, 1], [78, 0, 0]]
