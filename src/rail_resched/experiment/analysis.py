"""Score stored runs against reference fronts and build the result tables.

Deterministic rules run once, so their single IGD+ value is a constant, not a sample: the runs of
the baseline are compared with it by an exact sign test, and two stochastic algorithms by a
two-sided rank-sum test. IGD+ and the hypervolume ratio
are undefined (NaN) on an instance whose reference front is a single point; such an instance
keeps its found fraction but is left out of the IGD+ and hypervolume columns, the tests and
the Holm family.
"""

import csv
import json
import logging
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np
from numpy.typing import NDArray

from rail_resched.evaluation.indicators import normalised_igd_plus, score
from rail_resched.evaluation.stats import a12, holm, rank_sum_p, sign_test_p
from rail_resched.experiment.grid import ExperimentConfig, run_path
from rail_resched.experiment.records import RunRecord, as_points, load_exact, load_run
from rail_resched.pareto import unique_front
from rail_resched.solvers.registry import DETERMINISTIC

LOGGER = logging.getLogger(__name__)
SIGNIFICANCE = 0.05
NO_EFFECT = 0.5
NAN = float("nan")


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
    points = [as_points(record.objectives) for record in instance_records(config, run_dir, name)]
    front, _ = unique_front(np.vstack(points))
    return front


def instance_records(config: ExperimentConfig, run_dir: Path, name: str) -> list[RunRecord]:
    """Every stored run on instance ``name``, algorithm by algorithm in config order."""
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
        for record in instance_records(config, run_dir, name):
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
    """Mean and std per cell, A12 and Holm-corrected p against the first algorithm."""
    baseline = config.algorithms[0]
    cells = []
    for name in dict.fromkeys(s.instance for s in scores):
        reference = _values(scores, name, baseline)
        for algorithm in config.algorithms:
            subset = [s for s in scores if s.instance == name and s.algorithm == algorithm]
            values = _values(scores, name, algorithm)
            cells.append(_cell(name, algorithm, subset, values, reference))
    compared = [i for i, c in enumerate(cells) if c.algorithm != baseline and not np.isnan(c.p_raw)]
    adjusted = holm([cells[i].p_raw for i in compared])
    for i, p in zip(compared, adjusted, strict=True):
        cells[i] = replace(cells[i], p_holm=p)
    return cells


def _cell(
    name: str, algorithm: str, subset: list[RunScore], values: list[float], reference: list[float]
) -> CellSummary:
    igd = [s.igd_plus for s in subset]
    hv = [s.hv_ratio for s in subset]
    undefined = bool(np.isnan(igd).all())
    return CellSummary(
        instance=name,
        algorithm=algorithm,
        runs=len(subset),
        igd_mean=float(np.mean(igd)),
        igd_std=_std(igd),
        hv_mean=float(np.mean(hv)),
        hv_std=_std(hv),
        found_mean=float(np.mean([s.found_fraction for s in subset])),
        a12_vs_baseline=NAN if undefined else a12(values, reference),
        p_raw=NAN if undefined else _p_value(values, reference),
        p_holm=NAN if undefined else 1.0,
    )


def _std(values: list[float]) -> float:
    return float(np.std(values, ddof=1)) if len(values) > 1 else 0.0


def _p_value(values: list[float], reference: list[float]) -> float:
    if len(values) == 1:
        return sign_test_p(reference, values[0])
    if len(reference) == 1:
        return sign_test_p(values, reference[0])
    return rank_sum_p(values, reference)


def _values(scores: list[RunScore], name: str, algorithm: str) -> list[float]:
    return [s.igd_plus for s in scores if s.instance == name and s.algorithm == algorithm]


def convergence(
    config: ExperimentConfig, run_dir: Path, fronts: dict[str, NDArray[np.float64]]
) -> list[dict[str, float | str]]:
    """Median normalised IGD+ over runs at every evaluation count, per instance and algorithm.

    Instances with a single-point reference front have no normalised IGD+ and are skipped.
    """
    rows: list[dict[str, float | str]] = []
    for name, front in fronts.items():
        if len(front) == 1:
            continue
        curves: dict[tuple[str, int], list[float]] = {}
        for record in instance_records(config, run_dir, name):
            for evaluations, points in record.history:
                value = normalised_igd_plus(as_points(points), front)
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
    single = sorted({c.instance for c in cells if np.isnan(c.igd_mean)})
    lines = [
        f"Reference: {config.reference} front. Budget {config.search.max_evaluations} "
        f"evaluations, {config.runs} runs per stochastic algorithm, {instances} instances. "
        f"Comparisons are against `{baseline}` on IGD+ (two-sided rank-sum, or an exact sign "
        "test of its runs against the single value of a deterministic rule; Holm-corrected "
        f"over all cells, alpha {SIGNIFICANCE}). A12 = P(algorithm IGD+ > {baseline} IGD+), "
        f"for a rule the share of `{baseline}` runs below its value, ties counted half; above "
        f"0.5 means `{baseline}` is better. IGD+ and HV are computed on objectives "
        "normalised by the reference front's ideal and nadir points; an objective with no "
        "range on the front is dropped. IGD+ is pooled as a median, per-instance means follow. "
        f"{_single_point_note(single)}",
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
        igd = _median_iqr(_finite([s.igd_plus for s in subset]))
        hv = _pm(_finite([s.hv_ratio for s in subset]))
        tally = _tally(algorithm, baseline, own)
        lines.append(f"| {algorithm} | {igd} | {hv} | {found:.1f} % | {planned} | {tally} |")
    return lines


def _tally(algorithm: str, baseline: str, own: list[CellSummary]) -> str:
    own = [c for c in own if not np.isnan(c.a12_vs_baseline)]
    if algorithm == baseline or not own:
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
        compared = c.algorithm != baseline and not np.isnan(c.p_holm)
        p = f"{c.p_holm:.2g}" if compared else "n/a"
        a = f"{c.a12_vs_baseline:.2f}" if compared else "n/a"
        igd = "n/a" if np.isnan(c.igd_mean) else f"{c.igd_mean:.3f} ± {c.igd_std:.3f}"
        hv = "n/a" if np.isnan(c.hv_mean) else f"{c.hv_mean:.3f} ± {c.hv_std:.3f}"
        lines.append(
            f"| {c.algorithm} | {c.runs} | {igd} | {hv} | {100 * c.found_mean:.0f} % | {a} | {p} |"
        )
    return lines


def _single_point_note(instances: list[str]) -> str:
    if not instances:
        return "No reference front is a single point."
    return (
        f"Single-point reference fronts ({', '.join(instances)}) have no range to normalise by: "
        "they count in the found column only, not in IGD+, HV or the tests."
    )


def _finite(values: list[float]) -> list[float]:
    return [v for v in values if not np.isnan(v)]


def _median_iqr(values: list[float]) -> str:
    if not values:
        return "n/a"
    low, mid, high = np.percentile(values, [25, 50, 75])
    return f"{mid:.3f} [{low:.3f}, {high:.3f}]"


def _pm(values: list[float]) -> str:
    if not values:
        return "n/a"
    return f"{np.mean(values):.3f} ± {_std(values):.3f}"
