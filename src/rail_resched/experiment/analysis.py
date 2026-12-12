"""Score stored runs against reference fronts and build the result tables.

Deterministic rules run once; for the statistics their value is repeated once per seed of the
stochastic algorithms, which is what rerunning them would give.
"""

import csv
import json
import logging
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np
from numpy.typing import NDArray

from rail_resched.evaluation.indicators import Normaliser, igd_plus, score
from rail_resched.evaluation.stats import a12, holm, rank_sum_p
from rail_resched.experiment.grid import ExperimentConfig, run_path
from rail_resched.experiment.records import RunRecord, as_points, load_exact, load_run
from rail_resched.pareto import unique_front
from rail_resched.solvers.registry import DETERMINISTIC

LOGGER = logging.getLogger(__name__)
SIGNIFICANCE = 0.05
NO_EFFECT = 0.5


@dataclass(frozen=True)
class RunScore:
    """Indicators of one run."""

    instance: str
    algorithm: str
    run: int
    igd_plus: float
    hv_ratio: float
    found_fraction: float
    found_planned: bool
    evaluations: int
    seconds: float


@dataclass(frozen=True)
class CellSummary:
    """One algorithm on one instance, against the baseline algorithm."""

    instance: str
    algorithm: str
    runs: int
    igd_mean: float
    igd_std: float
    hv_mean: float
    hv_std: float
    found_mean: float
    a12_vs_baseline: float
    p_raw: float
    p_holm: float


def load_experiment(run_dir: Path) -> ExperimentConfig:
    """Read the config stored in ``run_dir/run.json`` by the grid."""
    payload = json.loads((run_dir / "run.json").read_text(encoding="utf-8"))
    return ExperimentConfig.model_validate(payload["config"])


def reference_fronts(config: ExperimentConfig, run_dir: Path) -> dict[str, NDArray[np.float64]]:
    """Reference front per instance; instances without a proven exact front are left out."""
    fronts = {}
    for path in config.instances:
        name = path.stem
        if config.reference == "exact":
            if config.exact_dir is None:
                raise ValueError("reference 'exact' needs exact_dir")
            stored = load_exact(config.exact_dir / f"{name}.json")
            if not stored.proven:
                LOGGER.warning("%s: front not proven, excluded from exact-front metrics", name)
                continue
            fronts[name] = stored.front.objectives.astype(np.float64)
        else:
            fronts[name] = _union_front(config, run_dir, name)
    return fronts


def _union_front(config: ExperimentConfig, run_dir: Path, name: str) -> NDArray[np.float64]:
    points = [as_points(record.objectives) for record in _records(config, run_dir, name)]
    front, _ = unique_front(np.vstack(points))
    return front


def _records(config: ExperimentConfig, run_dir: Path, name: str) -> list[RunRecord]:
    records = []
    for algorithm in config.algorithms:
        runs = 1 if algorithm in DETERMINISTIC else config.runs
        records += [load_run(run_path(run_dir, name, algorithm, r)) for r in range(runs)]
    return records


def score_runs(
    config: ExperimentConfig, run_dir: Path, fronts: dict[str, NDArray[np.float64]]
) -> list[RunScore]:
    """Indicators of every stored run on every instance that has a reference front."""
    scores = []
    for name, front in fronts.items():
        for record in _records(config, run_dir, name):
            points = as_points(record.objectives)
            result = score(points, front)
            scores.append(
                RunScore(
                    instance=name,
                    algorithm=record.algorithm,
                    run=record.run,
                    igd_plus=result.igd_plus,
                    hv_ratio=result.hv_ratio,
                    found_fraction=result.found_fraction,
                    found_planned=bool((points[:, 1:] == 0).all(axis=1).any()),
                    evaluations=record.evaluations,
                    seconds=record.seconds,
                )
            )
    return scores


def summarise(config: ExperimentConfig, scores: list[RunScore]) -> list[CellSummary]:
    """Mean and std per cell, A12 and Holm-corrected rank-sum p against the first algorithm."""
    baseline = config.algorithms[0]
    cells = []
    for name in dict.fromkeys(s.instance for s in scores):
        reference = _values(scores, name, baseline, config.runs)
        for algorithm in config.algorithms:
            subset = [s for s in scores if s.instance == name and s.algorithm == algorithm]
            values = _values(scores, name, algorithm, config.runs)
            cells.append(_cell(name, algorithm, subset, values, reference))
    compared = [i for i, c in enumerate(cells) if c.algorithm != baseline]
    adjusted = holm([cells[i].p_raw for i in compared])
    for i, p in zip(compared, adjusted, strict=True):
        cells[i] = replace(cells[i], p_holm=p)
    return cells


def _cell(
    name: str, algorithm: str, subset: list[RunScore], values: list[float], reference: list[float]
) -> CellSummary:
    igd = [s.igd_plus for s in subset]
    hv = [s.hv_ratio for s in subset]
    return CellSummary(
        instance=name,
        algorithm=algorithm,
        runs=len(subset),
        igd_mean=float(np.mean(igd)),
        igd_std=_std(igd),
        hv_mean=float(np.mean(hv)),
        hv_std=_std(hv),
        found_mean=float(np.mean([s.found_fraction for s in subset])),
        a12_vs_baseline=a12(values, reference),
        p_raw=rank_sum_p(values, reference),
        p_holm=1.0,
    )


def _std(values: list[float]) -> float:
    return float(np.std(values, ddof=1)) if len(values) > 1 else 0.0


def _values(scores: list[RunScore], name: str, algorithm: str, runs: int) -> list[float]:
    values = [s.igd_plus for s in scores if s.instance == name and s.algorithm == algorithm]
    return values * runs if algorithm in DETERMINISTIC else values


def convergence(
    config: ExperimentConfig, run_dir: Path, fronts: dict[str, NDArray[np.float64]]
) -> list[dict[str, float | str]]:
    """Median normalised IGD+ over runs at every evaluation count, per instance and algorithm."""
    rows: list[dict[str, float | str]] = []
    for name, front in fronts.items():
        normalise = Normaliser.from_front(front)
        reference = normalise(front)
        curves: dict[tuple[str, int], list[float]] = {}
        for record in _records(config, run_dir, name):
            for evaluations, points in record.history:
                value = igd_plus(normalise(as_points(points)), reference)
                curves.setdefault((record.algorithm, evaluations), []).append(value)
        rows += [
            {
                "instance": name,
                "algorithm": algorithm,
                "evaluations": evaluations,
                "igd_plus_median": float(np.median(values)),
            }
            for (algorithm, evaluations), values in sorted(curves.items())
        ]
    return rows


def write_csv(rows: Sequence[Mapping[str, object]], path: Path) -> None:
    """Write dictionaries with identical keys as CSV."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def markdown_tables(
    config: ExperimentConfig, scores: list[RunScore], cells: list[CellSummary]
) -> str:
    """Aggregate table over instances, then one table per instance."""
    lines = _aggregate_lines(config, scores, cells)
    for name in dict.fromkeys(c.instance for c in cells):
        lines += _instance_lines(config.algorithms[0], name, cells)
    return "\n".join(lines) + "\n"


def _aggregate_lines(
    config: ExperimentConfig, scores: list[RunScore], cells: list[CellSummary]
) -> list[str]:
    baseline = config.algorithms[0]
    instances = len({c.instance for c in cells})
    lines = [
        f"Reference: {config.reference} front. Budget {config.search.max_evaluations} "
        f"evaluations, {config.runs} runs per stochastic algorithm, {instances} instances. "
        f"Comparisons are against `{baseline}` (two-sided rank-sum on IGD+, Holm-corrected "
        f"over all cells, alpha {SIGNIFICANCE}). A12 = P(algorithm IGD+ > {baseline} IGD+); "
        f"above 0.5 means `{baseline}` is better. IGD+ is pooled as a median because "
        "normalisation scales differ between instances; per-instance means follow.",
        "",
        "| Algorithm | IGD+ median [IQR] | HV ratio mean ± std | Reference points found | "
        "Runs that kept the planned order | "
        f"Instances where `{baseline}` is better / worse / no difference | Median A12 |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for algorithm in config.algorithms:
        subset = [s for s in scores if s.algorithm == algorithm]
        own = [c for c in cells if c.algorithm == algorithm]
        found = 100 * np.mean([s.found_fraction for s in subset])
        planned = f"{sum(s.found_planned for s in subset)} / {len(subset)}"
        igd, hv = _median_iqr([s.igd_plus for s in subset]), _pm([s.hv_ratio for s in subset])
        tally = _tally(algorithm, baseline, own)
        lines.append(f"| {algorithm} | {igd} | {hv} | {found:.1f} % | {planned} | {tally} |")
    return lines


def _tally(algorithm: str, baseline: str, own: list[CellSummary]) -> str:
    if algorithm == baseline:
        return "n/a | n/a"
    significant = [c for c in own if c.p_holm < SIGNIFICANCE]
    better = sum(c.a12_vs_baseline > NO_EFFECT for c in significant)
    worse = sum(c.a12_vs_baseline < NO_EFFECT for c in significant)
    median = float(np.median([c.a12_vs_baseline for c in own]))
    return f"{better} / {worse} / {len(own) - better - worse} | {median:.2f}"


def _instance_lines(baseline: str, name: str, cells: list[CellSummary]) -> list[str]:
    lines = [
        "",
        f"### {name}",
        "",
        "| Algorithm | Runs | IGD+ | HV ratio | Found | A12 | p (Holm) |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for c in (c for c in cells if c.instance == name):
        p = "n/a" if c.algorithm == baseline else f"{c.p_holm:.2g}"
        a = "n/a" if c.algorithm == baseline else f"{c.a12_vs_baseline:.2f}"
        lines.append(
            f"| {c.algorithm} | {c.runs} | {c.igd_mean:.3f} ± {c.igd_std:.3f} | "
            f"{c.hv_mean:.3f} ± {c.hv_std:.3f} | {100 * c.found_mean:.0f} % | {a} | {p} |"
        )
    return lines


def _median_iqr(values: list[float]) -> str:
    low, mid, high = np.percentile(values, [25, 50, 75])
    return f"{mid:.3f} [{low:.3f}, {high:.3f}]"


def _pm(values: list[float]) -> str:
    return f"{np.mean(values):.3f} ± {_std(values):.3f}"
