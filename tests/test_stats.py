import pytest

from rail_resched.evaluation.stats import a12, holm, rank_sum_p, sign_test_p


def test_a12_hand_computed():
    assert a12([1, 2, 3], [1, 2, 3]) == pytest.approx(0.5)
    assert a12([4, 5], [1, 2]) == 1.0
    assert a12([1, 3], [2, 2]) == pytest.approx(0.5)
    assert a12([2], [2, 1]) == pytest.approx(0.75)


def test_holm_hand_computed():
    assert holm([0.01, 0.04, 0.03]) == pytest.approx([0.03, 0.06, 0.06])
    assert holm([0.5, 0.9]) == pytest.approx([1.0, 1.0])


def test_rank_sum_detects_a_shift_and_handles_constants():
    assert rank_sum_p(list(range(30)), [x + 100 for x in range(30)]) < 1e-6
    assert rank_sum_p([0.0] * 5, [0.0] * 5) == 1.0


def test_sign_test_hand_computed_and_drops_ties():
    assert sign_test_p([1.0] * 15 + [-1.0] * 15, 0.0) == pytest.approx(1.0)
    assert sign_test_p([0.0, 0.0, 1.0, 2.0, 3.0, 4.0, 5.0], 0.0) == pytest.approx(2 / 32)
    assert sign_test_p([3.0] * 4, 3.0) == 1.0
