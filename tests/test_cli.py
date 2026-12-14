import csv
import json
from dataclasses import replace
from pathlib import Path

import pytest

from factories import line_instance
from rail_resched.cli import main
from rail_resched.evaluation.indicators import FrontScores
from rail_resched.experiment.solve import score_line
from rail_resched.problem.instance import Blockage, PrimaryDelay, save_instance

ROOT = Path(__file__).resolve().parents[1]


def tiny_instances(directory: Path) -> list[Path]:
    """A delay and a blockage instance with four trains each, quick for the MILP."""
    delay = line_instance([0, 10, 20, 30], [5, 5], delays=(PrimaryDelay(0, 25),))
    blockage = line_instance([0, 8, 16, 24], [5, 5], blockages=(Blockage(2, 4, 40),))
    paths = []
    for name, instance in (("tiny_delay", delay), ("tiny_block", blockage)):
        path = directory / f"{name}.json"
        save_instance(replace(instance, name=name), path)
        paths.append(path)
    return paths


@pytest.fixture(autouse=True)
def in_repo_root(monkeypatch):
    monkeypatch.chdir(ROOT)


def test_solve_with_exact_then_marey(tmp_path, capsys):
    out = tmp_path / "quick"
    scenario = tiny_instances(tmp_path)[0]
    args = [
        "solve",
        "--scenario",
        str(scenario),
        "--algo",
        "nsga2",
        "--config",
        "configs/smoke.yaml",
    ]
    assert main([*args, "--out", str(out), "--with-exact"]) == 0
    front = json.loads((out / "front.json").read_text())
    assert front["evaluations"] <= 400
    assert front["exact_objectives"]
    assert "IGD+" in capsys.readouterr().out
    assert main(["plot", "--run", str(out), "--kind", "marey"]) == 0
    assert (out / "marey.png").stat().st_size > 0


def test_smoke_grid_runs_resumes_and_analyses(tmp_path):
    paths = tiny_instances(tmp_path)
    config = tmp_path / "grid.yaml"
    text = (ROOT / "configs" / "experiment_smoke.yaml").read_text()
    text = text.replace("results/smoke/exact", str(tmp_path / "exact"))
    text = text.replace("instances/small_01.json", str(paths[0]))
    config.write_text(text.replace("instances/small_02.json", str(paths[1])))
    exact_args = ["exact", "--instances", *map(str, paths), "--enumerate"]
    assert main([*exact_args, "--out", str(tmp_path / "exact"), "--jobs", "2"]) == 0
    run = tmp_path / "grid"
    assert main(["experiment", "--config", str(config), "--out", str(run), "--jobs", "2"]) == 0
    records = sorted(run.rglob("run_*.json"))
    assert len(records) == 2 * (4 * 3 + 2)
    stamp = records[0].stat().st_mtime_ns
    assert main(["experiment", "--config", str(config), "--out", str(run)]) == 0
    assert records[0].stat().st_mtime_ns == stamp
    assert main(["analyse", "--run", str(run), "--figures", str(tmp_path / "fig")]) == 0
    with (run / "summary.csv").open() as handle:
        assert len(list(csv.DictReader(handle))) == 2 * 6
    assert "| nsga2 |" in (run / "table.md").read_text()
    assert (tmp_path / "fig" / "convergence_grid.png").exists()
    recovery = tmp_path / "recovery"
    assert main(["recovery", "--runs", str(run), "--out", str(recovery)]) == 0
    with (recovery / "recovery.csv").open() as handle:
        rows = list(csv.DictReader(handle))
    assert len(rows) == 2 * 4
    assert {row["checkpoint_step"] for row in rows} == {"10"}
    assert "| tiny_delay |" in (recovery / "table.md").read_text()
    assert "tracked_tree_clean" in json.loads((recovery / "run.json").read_text())


def test_make_scenario_reproduces_committed_instances(tmp_path):
    assert (
        main(["make-scenario", "--config", "configs/instances.yaml", "--out", str(tmp_path)]) == 0
    )
    for path in sorted((ROOT / "instances").glob("*.json")):
        assert (tmp_path / path.name).read_text() == path.read_text()


def test_missing_scenario_fails_loudly(tmp_path):
    with pytest.raises(FileNotFoundError, match="instance file not found"):
        main(["solve", "--scenario", str(tmp_path / "x.json"), "--out", str(tmp_path)])


def test_scale_headway_writes_paired_instances(tmp_path):
    paths = tiny_instances(tmp_path)
    out = tmp_path / "shorter"
    args = ["scale-headway", "--instances", *map(str, paths), "--factor", "0.8", "--out", str(out)]
    assert main(args) == 0
    for path in paths:
        scaled = json.loads((out / path.name).read_text())
        assert scaled["infrastructure"]["headway_min"] == 12
        assert scaled["source"]["headway_factor"] == "4/5"


def test_single_point_exact_front_reports_undefined_igd():
    nan = float("nan")
    line = score_line(FrontScores(igd_plus=nan, hv_ratio=nan, found_fraction=1.0))
    assert line == "single-point exact front: IGD+ and HV ratio undefined  exact points found 100 %"
    assert "nan" not in line
    assert score_line(FrontScores(0.25, 0.5, 0.5)).startswith("IGD+ 0.250  HV ratio 0.500")
