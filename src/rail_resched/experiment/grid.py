"""The experiment grid: every algorithm on every instance for several seeds, in parallel.

Each run writes ``runs/<instance>/<algorithm>/run_XX.json``. Existing files are skipped, so an
interrupted grid resumes where it stopped. Deterministic rules run once.
"""

import logging
import time
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import numpy as np
from pydantic import BaseModel, ConfigDict, Field

from rail_resched.config import load_yaml_model
from rail_resched.experiment.records import RunRecord, save_run
from rail_resched.problem.instance import load_instance
from rail_resched.problem.rescheduling import ReschedulingProblem
from rail_resched.runmeta import write_run_metadata
from rail_resched.solvers.archive import ArchivingProblem
from rail_resched.solvers.registry import DETERMINISTIC, get_solver
from rail_resched.solvers.settings import SearchSettings

LOGGER = logging.getLogger(__name__)


class ExperimentConfig(BaseModel):
    """A grid of instances, algorithms and seeds.

    Attributes
    ----------
    instances
        Instance JSON paths.
    reference
        ``exact`` scores against fronts in ``exact_dir``; ``union`` against the union of all
        runs on the instance.
    exact_dir
        Directory with ``<instance>.json`` from ``rail-resched exact``.
    algorithms
        Names from :data:`rail_resched.solvers.registry.SOLVERS`; the first is the one the
        statistics compare every other algorithm with.
    runs
        Independent runs per stochastic algorithm and instance.
    seed
        Root seed.
    search
        Budget and operator settings shared by every algorithm.
    """

    model_config = ConfigDict(frozen=True, extra="forbid")

    instances: list[Path] = Field(min_length=1)
    reference: Literal["exact", "union"]
    exact_dir: Path | None = None
    algorithms: list[str] = Field(min_length=1)
    runs: int = Field(gt=0)
    seed: int = Field(ge=0)
    search: SearchSettings


def load_experiment_config(path: Path) -> ExperimentConfig:
    """Read and validate an experiment YAML file."""
    return load_yaml_model(ExperimentConfig, path)


@dataclass(frozen=True)
class Task:
    """One run of the grid."""

    instance_path: Path
    instance_index: int
    algorithm: str
    algorithm_index: int
    run: int
    seed: int
    search: SearchSettings
    out_path: Path


def run_path(root: Path, instance: str, algorithm: str, run: int) -> Path:
    """Location of one run record."""
    return root / "runs" / instance / algorithm / f"run_{run:02d}.json"


def plan_tasks(config: ExperimentConfig, out_dir: Path) -> list[Task]:
    """Every run of the grid whose record does not exist yet."""
    tasks = []
    for i, path in enumerate(config.instances):
        for a, algorithm in enumerate(config.algorithms):
            get_solver(algorithm)
            runs = 1 if algorithm in DETERMINISTIC else config.runs
            for run in range(runs):
                target = run_path(out_dir, path.stem, algorithm, run)
                if not target.exists():
                    tasks.append(
                        Task(path, i, algorithm, a, run, config.seed, config.search, target)
                    )
    return tasks


def execute(task: Task) -> Path:
    """Run one task and write its record."""
    instance = load_instance(task.instance_path)
    key = [task.seed, task.instance_index, task.algorithm_index, task.run]
    rng = np.random.default_rng(np.random.SeedSequence(key))
    archive = ArchivingProblem(ReschedulingProblem(instance))
    started = time.perf_counter()
    get_solver(task.algorithm)(instance, archive, task.search, rng)
    record = RunRecord(
        instance=instance.name,
        algorithm=task.algorithm,
        run=task.run,
        seed_key=key,
        evaluations=archive.evaluations,
        seconds=round(time.perf_counter() - started, 4),
        objectives=archive.objectives.astype(np.int64).tolist(),
        genomes=archive.genomes.tolist(),
        history=[(s.evaluations, s.objectives.astype(np.int64).tolist()) for s in archive.history],
    )
    save_run(record, task.out_path)
    return task.out_path


def run_grid(config: ExperimentConfig, out_dir: Path, jobs: int) -> int:
    """Run all missing tasks with ``jobs`` worker processes and return how many ran."""
    write_run_metadata(config, config.seed, out_dir)
    tasks = plan_tasks(config, out_dir)
    LOGGER.info("%d runs to do with %d jobs", len(tasks), jobs)
    if jobs <= 1:
        for task in tasks:
            execute(task)
        return len(tasks)
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        for done, _ in enumerate(pool.map(execute, tasks, chunksize=4), start=1):
            if done % 50 == 0:
                LOGGER.info("%d of %d runs done", done, len(tasks))
    return len(tasks)
