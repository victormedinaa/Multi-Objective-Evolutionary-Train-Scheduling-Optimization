import math

import numpy as np
import pytest

from rail_resched.evaluation.recovery import (
    NEVER,
    censored_quantile,
    first_recovery,
    summarise_recovery,
)
from rail_resched.experiment.recovery_report import RecoveryRow, recovery_markdown

FRONT = np.array([[192.0, 1.0, 0.0], [329.0, 0.0, 0.0]])


def _archive(*points):
    return np.array(points, dtype=np.float64).reshape(-1, 3)


def test_recovery_is_the_first_checkpoint_holding_every_front_point():
    history = [
        (20, _archive([329, 0, 0])),
        (40, _archive([329, 0, 0], [241, 0, 1])),
        (60, _archive([192, 1, 0], [241, 0, 1], [329, 0, 0])),
        (80, _archive([192, 1, 0], [329, 0, 0])),
    ]
    assert first_recovery(history, FRONT) == 60


def test_near_miss_is_not_a_recovery():
    history = [(20, _archive([329, 0, 0], [192, 1, 1])), (40, _archive([329, 0, 0]))]
    assert first_recovery(history, FRONT) is None


def test_single_point_front_found_in_first_batch():
    assert first_recovery([(20, _archive([329, 0, 0]))], FRONT[1:]) == 20


def test_quantiles_match_numpy_without_censoring():
    values = [20, 40, 60, 80]
    assert censored_quantile(values, 0.25) == pytest.approx(35.0)
    assert censored_quantile(values, 0.5) == pytest.approx(50.0)
    assert censored_quantile(values, 0.75) == pytest.approx(65.0)
    for q in (0.0, 0.1, 0.5, 0.9, 1.0):
        assert censored_quantile(values, q) == pytest.approx(np.quantile(values, q))


def test_quantile_touching_a_censored_run_is_never():
    values = [40, None, 20]
    assert censored_quantile(values, 0.5) == 40.0
    assert censored_quantile(values, 0.25) == pytest.approx(30.0)
    assert math.isinf(censored_quantile(values, 0.75))
    assert math.isinf(censored_quantile([20, None], 0.5))


def test_summary_counts_runs_that_never_recovered():
    summary = summarise_recovery([100, 120, None, 140])
    assert (summary.runs, summary.never) == (4, 1)
    assert summary.q1 == pytest.approx(115.0)
    assert summary.median == pytest.approx(130.0)
    assert math.isinf(summary.q3)


@pytest.mark.parametrize(("values", "q"), [([], 0.5), ([1], 1.5), ([1], -0.1)])
def test_invalid_quantile_input_raises(values, q):
    with pytest.raises(ValueError, match="at least one value"):
        censored_quantile(values, q)


def test_table_marks_partial_and_total_misses():
    def row(algorithm, never, median, q3):
        return RecoveryRow("grid", "small_06", 2, algorithm, 30, never, median, 100.0, q3, 20)

    table = recovery_markdown(
        [
            row("nsga2", 0, 140.0, 180.0),
            row("half", 12, 300.0, NEVER),
            row("random", 30, NEVER, NEVER),
        ]
    )
    assert "| small_06 | 2 | 140 [100, 180] | 300 [100, not reached], 12 of 30 never |" in table
    assert "never (30 of 30 runs) |" in table
    assert "checkpoints every 20 evaluations" in table
