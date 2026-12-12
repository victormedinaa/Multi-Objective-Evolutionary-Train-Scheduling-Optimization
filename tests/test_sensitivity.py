from fractions import Fraction

import numpy as np
import pytest
from hypothesis import given
from hypothesis import strategies as st

from factories import conflict_instance, instances
from rail_resched.data.sensitivity import SensitivityError, rescale_time, scale_headway
from rail_resched.problem.instance import instance_from_dict, instance_to_dict
from rail_resched.problem.objectives import evaluate


def random_decisions(n: int, rng: np.random.Generator) -> tuple[np.ndarray, np.ndarray]:
    count = 32
    order = np.array([rng.permutation(n) for _ in range(count)], dtype=np.int64)
    cancelled = rng.random((count, n)) < 0.3
    return order, cancelled


@given(instances(), st.sampled_from([2, 3, 5, 12]), st.integers(0, 2**32 - 1))
def test_finer_time_unit_scales_delay_and_keeps_other_objectives(instance, units, seed):
    order, cancelled = random_decisions(instance.n_trains, np.random.default_rng(seed))
    minutes = evaluate(instance, order, cancelled)
    finer = evaluate(rescale_time(instance, units), order, cancelled)
    assert np.array_equal(finer[:, 0], minutes[:, 0] * units)
    assert np.array_equal(finer[:, 1:], minutes[:, 1:])


@pytest.mark.parametrize(
    ("factor", "headway", "unit_s"), [("0.8", 12, "12"), ("1.2", 18, "12"), ("1", 3, "60")]
)
def test_scaled_headway_is_exact_in_the_new_unit(factor, headway, unit_s):
    scaled = scale_headway(conflict_instance(), Fraction(factor))
    assert scaled.infrastructure.headway_min == headway
    assert scaled.source["time_unit_s"] == unit_s
    assert instance_to_dict(instance_from_dict(instance_to_dict(scaled))) == instance_to_dict(
        scaled
    )


def test_shorter_headway_never_increases_delay_of_the_planned_order():
    instance = conflict_instance()
    planned = np.arange(instance.n_trains, dtype=np.int64)[None]
    kept = np.zeros((1, instance.n_trains), dtype=bool)
    shorter = evaluate(scale_headway(instance, Fraction("0.8")), planned, kept)[0, 0]
    longer = evaluate(scale_headway(instance, Fraction("1.2")), planned, kept)[0, 0]
    assert shorter <= longer


@pytest.mark.parametrize("factor", [Fraction(0), Fraction(-1), Fraction(1, 7)])
def test_factor_without_whole_seconds_is_rejected(factor):
    with pytest.raises(SensitivityError):
        scale_headway(conflict_instance(), factor)


def test_rescaling_twice_is_rejected():
    with pytest.raises(SensitivityError):
        scale_headway(scale_headway(conflict_instance(), Fraction("0.8")), Fraction("0.8"))
