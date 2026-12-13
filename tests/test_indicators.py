import numpy as np
import pytest
from hypothesis import given, settings
from hypothesis import strategies as st
from hypothesis.extra.numpy import arrays

from rail_resched.evaluation.indicators import Normaliser, normalised_igd_plus, score

TWELVE_SECOND_UNITS_PER_MINUTE = 5


def test_normalised_igd_plus_hand_computed_2d():
    front = np.array([[0.0, 4.0], [2.0, 0.0]])
    result = score(np.array([[1.0, 4.0]]), front)
    assert result.igd_plus == pytest.approx((0.5 + 1.0) / 2)
    assert result.hv_ratio == pytest.approx((0.6 * 0.1) / 0.21)
    assert result.found_fraction == 0.0


def test_normalised_igd_plus_hand_computed_3d():
    front = np.array([[0.0, 0.0, 2.0], [0.0, 2.0, 0.0], [2.0, 0.0, 0.0]])
    result = score(np.array([[1.0, 1.0, 1.0]]), front)
    assert result.igd_plus == pytest.approx(np.sqrt(0.5))


def test_degenerate_objective_is_dropped():
    front = np.array([[400.0, 1.0, 0.0], [413.0, 0.0, 0.0]])
    normaliser = Normaliser.from_front(front)
    np.testing.assert_array_equal(normaliser.kept, [True, True, False])
    assert normaliser(front).shape == (2, 2)
    np.testing.assert_array_equal(normaliser.reference, [1.1, 1.1])
    points = np.array([[413.0, 0.0, 2.0], [426.0, 1.0, 0.0]])
    assert normalised_igd_plus(points, front) == pytest.approx((1.0 + 0.0) / 2)
    worse_only_in_dropped = front + np.array([0.0, 0.0, 7.0])
    assert score(worse_only_in_dropped, front).igd_plus == 0.0
    assert score(worse_only_in_dropped, front).hv_ratio == pytest.approx(1.0)


def test_single_point_front_has_no_igd_plus_or_hv():
    front = np.array([[102.0, 0.0, 0.0]])
    missed = score(np.array([[150.0, 0.0, 1.0]]), front)
    assert np.isnan(missed.igd_plus)
    assert np.isnan(missed.hv_ratio)
    assert missed.found_fraction == 0.0
    assert score(front, front).found_fraction == 1.0
    assert np.isnan(normalised_igd_plus(front, front))


fronts = arrays(np.int64, st.tuples(st.integers(2, 6), st.just(3)), elements=st.integers(0, 50))
approximations = arrays(
    np.int64, st.tuples(st.integers(1, 6), st.just(3)), elements=st.integers(0, 80)
)


@settings(max_examples=60, deadline=None)
@given(fronts, approximations)
def test_scores_do_not_change_with_twelve_second_units(front, points):
    unit = np.array([TWELVE_SECOND_UNITS_PER_MINUTE, 1, 1])
    minutes = score(points.astype(np.float64), front.astype(np.float64))
    twelve_seconds = score((points * unit).astype(np.float64), (front * unit).astype(np.float64))
    np.testing.assert_allclose(
        [twelve_seconds.igd_plus, twelve_seconds.hv_ratio, twelve_seconds.found_fraction],
        [minutes.igd_plus, minutes.hv_ratio, minutes.found_fraction],
        rtol=1e-12,
        equal_nan=True,
    )
