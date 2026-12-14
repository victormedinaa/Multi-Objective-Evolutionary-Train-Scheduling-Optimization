"""Evaluations to recover the full exact front, per grid, instance and algorithm.

Reads the archive history stored in every run record of finished grids scored against exact
fronts. The history has one checkpoint per evaluation batch, so the reported counts are upper
bounds at the batch size.
"""

import json
import math
from collections.abc import Sequence
from dataclasses import dataclass
from itertools import pairwise
from pathlib import Path

import numpy as np
from numpy.typing import NDArray

from rail_resched.evaluation.recovery import first_recovery, summarise_recovery
from rail_resched.experiment.analysis import (
    instance_records,
    load_experiment,
    reference_fronts,
    write_csv,
)
from rail_resched.experiment.records import RunRecord, as_points
from rail_resched.runmeta import git_sha, package_versions, tracked_tree_clean
from rail_resched.solvers.registry import DETERMINISTIC


@dataclass(frozen=True)
class RecoveryRow:
    """Recovery statistics of one algorithm on one instance of one grid."""

    grid: str
    instance: str
    front_points: int
    algorithm: str
    runs: int
    never: int
    median: float
    q1: float
    q3: float
    checkpoint_step: int


def checkpoint_step(records: Sequence[RunRecord]) -> int:
    """Largest gap between consecutive checkpoints, counting from zero evaluations."""
    gaps = []
    for record in records:
        counts = [0, *(evaluations for evaluations, _ in record.history)]
        gaps += [later - earlier for earlier, later in pairwise(counts)]
    return max(gaps)


def grid_recovery(run_dir: Path) -> list[RecoveryRow]:
    """Recovery rows of every stochastic algorithm on every instance of one exact-front grid.

    Raises
    ------
    ValueError
        If the grid is scored against union fronts, which are not known to be complete.
    """
    config = load_experiment(run_dir)
    if config.reference != "exact":
        raise ValueError(f"{run_dir}: recovery needs exact reference fronts")
    stochastic = [a for a in config.algorithms if a not in DETERMINISTIC]
    rows = []
    for name, front in reference_fronts(config, run_dir).items():
        records = instance_records(config, run_dir, name)
        step = checkpoint_step(records)
        for algorithm in stochastic:
            own = [r for r in records if r.algorithm == algorithm]
            summary = summarise_recovery([_recovery(r, front) for r in own])
            rows.append(
                RecoveryRow(
                    grid=run_dir.name,
                    instance=name,
                    front_points=len(front),
                    algorithm=algorithm,
                    runs=summary.runs,
                    never=summary.never,
                    median=summary.median,
                    q1=summary.q1,
                    q3=summary.q3,
                    checkpoint_step=step,
                )
            )
    return rows


def _recovery(record: RunRecord, front: NDArray[np.float64]) -> int | None:
    return first_recovery([(e, as_points(points)) for e, points in record.history], front)


def _number(value: float) -> str:
    return "not reached" if math.isinf(value) else f"{value:g}"


def recovery_markdown(rows: Sequence[RecoveryRow]) -> str:
    """One table per grid: median [Q1, Q3] evaluations and runs that never recovered."""
    lines = [
        "Evaluations until the archive first holds every point of the exact front: median "
        "[Q1, Q3] over runs, with the number of runs that never did within the budget. A "
        "quantile that depends on such a run is 'not reached'; 'never' means no run did. "
        "Counts are read at checkpoints every "
        f"{max(r.checkpoint_step for r in rows)} evaluations, so each is an upper bound at "
        "that spacing.",
    ]
    for grid in dict.fromkeys(r.grid for r in rows):
        own = [r for r in rows if r.grid == grid]
        algorithms = list(dict.fromkeys(r.algorithm for r in own))
        lines += [
            "",
            f"### {grid}",
            "",
            "| Instance | Front points | " + " | ".join(algorithms) + " |",
        ]
        lines.append("| --- | --- |" + " --- |" * len(algorithms))
        for instance in dict.fromkeys(r.instance for r in own):
            cells = [r for r in own if r.instance == instance]
            body = " | ".join(_cell(r) for r in cells)
            lines.append(f"| {instance} | {cells[0].front_points} | {body} |")
    return "\n".join(lines) + "\n"


def _cell(row: RecoveryRow) -> str:
    if row.never == row.runs:
        return f"never ({row.runs} of {row.runs} runs)"
    text = f"{_number(row.median)} [{_number(row.q1)}, {_number(row.q3)}]"
    return f"{text}, {row.never} of {row.runs} never" if row.never else text


def write_recovery(run_dirs: Sequence[Path], out_dir: Path) -> list[RecoveryRow]:
    """Write ``recovery.csv``, ``table.md`` and ``run.json`` (HEAD, tree state, sources)."""
    rows = [row for run_dir in run_dirs for row in grid_recovery(run_dir)]
    out_dir.mkdir(parents=True, exist_ok=True)
    write_csv([vars(r) for r in rows], out_dir / "recovery.csv")
    (out_dir / "table.md").write_text(recovery_markdown(rows), encoding="utf-8")
    sources = {
        run_dir.as_posix(): json.loads((run_dir / "run.json").read_text(encoding="utf-8"))[
            "git_sha"
        ]
        for run_dir in run_dirs
    }
    metadata = {
        "command": "recovery",
        "runs": [run_dir.as_posix() for run_dir in run_dirs],
        "git_sha": git_sha(),
        "tracked_tree_clean": tracked_tree_clean(),
        "records_git_sha": sources,
        "packages": package_versions(),
    }
    text = json.dumps(metadata, indent=2, sort_keys=True) + "\n"
    (out_dir / "run.json").write_text(text, encoding="utf-8")
    return rows
