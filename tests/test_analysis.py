from pathlib import Path

import numpy as np
import pytest

from rail_resched.experiment.analysis import RunScore, markdown_tables, summarise
from rail_resched.experiment.grid import load_experiment_config

SMOKE = Path("configs/experiment_smoke.yaml")


def _score(instance, algorithm, run, igd, found):
    return RunScore(instance, algorithm, run, igd, igd, found, True, 10, 0.1)


def test_single_point_instance_is_left_out_of_tests_and_pooled_igd():
    config = load_experiment_config(SMOKE).model_copy(
        update={"algorithms": ["nsga2", "random"], "runs": 3}
    )
    scores = [
        _score(name, algorithm, run, igd, 1.0)
        for name, igd in (("multi", 0.0), ("single", float("nan")))
        for algorithm in ("nsga2", "random")
        for run in range(3)
    ]
    cells = summarise(config, scores)
    single = next(c for c in cells if c.instance == "single" and c.algorithm == "random")
    multi = next(c for c in cells if c.instance == "multi" and c.algorithm == "random")
    assert np.isnan(single.p_holm)
    assert np.isnan(single.a12_vs_baseline)
    assert multi.p_holm == 1.0
    table = markdown_tables(config, scores, cells)
    assert "Single-point reference fronts (single)" in table
    assert (
        "| random | 0.000 [0.000, 0.000] | 0.000 ± 0.000 | 100.0 % | 6 / 6 | 0 / 0 / 1 | 0.50 |"
        in table
    )
    assert "| random | 3 | n/a | n/a | 100 % | n/a | n/a |" in table


def test_rule_value_is_one_observation_not_one_per_seed():
    config = load_experiment_config(SMOKE).model_copy(
        update={"algorithms": ["nsga2", "fcfs"], "runs": 30}
    )
    runs = [0.1] * 10 + [0.9] * 20
    scores = [_score("multi", "nsga2", run, igd, 0.5) for run, igd in enumerate(runs)]
    scores.append(_score("multi", "fcfs", 0, 0.5, 0.5))
    rule = next(c for c in summarise(config, scores) if c.algorithm == "fcfs")
    sign_test_ten_of_thirty = 0.098737
    assert rule.p_raw == pytest.approx(sign_test_ten_of_thirty, abs=1e-6)
    assert rule.a12_vs_baseline == pytest.approx(10 / 30)
