"""One algorithm on one scenario, with its front, provenance and optional exact comparison."""

import json
import logging
import time
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from numpy.typing import NDArray

from rail_resched.config import RunConfig
from rail_resched.evaluation.indicators import FrontScores, score
from rail_resched.exact.epsilon import epsilon_constraint_front
from rail_resched.experiment.records import save_json
from rail_resched.problem.instance import load_instance
from rail_resched.problem.rescheduling import ReschedulingProblem
from rail_resched.runmeta import write_run_metadata
from rail_resched.solvers.archive import ArchivingProblem
from rail_resched.solvers.registry import get_solver

LOGGER = logging.getLogger(__name__)
FRONT_FILE = "front.json"


@dataclass(frozen=True, eq=False)
class SolveOutcome:
    """Front found by the algorithm and, if requested, its scores against the exact front."""

    objectives: NDArray[np.int64]
    exact: NDArray[np.int64] | None
    scores: FrontScores | None


def solve_scenario(
    scenario: Path, algorithm: str, config: RunConfig, out_dir: Path, with_exact: bool
) -> SolveOutcome:
    """Run ``algorithm`` on ``scenario`` and write ``front.json`` and ``run.json`` to ``out_dir``.

    Raises
    ------
    rail_resched.exact.milp.MissingSolverError
        If ``with_exact`` is set and highspy is not installed.
    """
    instance = load_instance(scenario)
    archive = ArchivingProblem(ReschedulingProblem(instance))
    started = time.perf_counter()
    get_solver(algorithm)(instance, archive, config.search, np.random.default_rng(config.seed))
    seconds = time.perf_counter() - started
    objectives = archive.objectives.astype(np.int64)
    exact = None
    scores = None
    if with_exact:
        exact = epsilon_constraint_front(instance, config.exact_time_limit_s).front.objectives
        scores = score(objectives.astype(np.float64), exact.astype(np.float64))
    write_run_metadata(config, config.seed, out_dir)
    save_json(
        {
            "scenario": str(scenario),
            "algorithm": algorithm,
            "evaluations": archive.evaluations,
            "seconds": round(seconds, 3),
            "objectives": objectives.tolist(),
            "genomes": archive.genomes.tolist(),
            "exact_objectives": None if exact is None else exact.tolist(),
        },
        out_dir / FRONT_FILE,
    )
    return SolveOutcome(objectives, exact, scores)


def score_line(scores: FrontScores) -> str:
    """One-line report of a front's scores; a single-point exact front has no IGD+ or HV."""
    found = f"exact points found {100 * scores.found_fraction:.0f} %"
    if np.isnan(scores.igd_plus):
        return f"single-point exact front: IGD+ and HV ratio undefined  {found}"
    return f"IGD+ {scores.igd_plus:.3f}  HV ratio {scores.hv_ratio:.3f}  {found}"


def read_front(run_dir: Path) -> dict[str, object]:
    """Read ``front.json`` from a ``solve`` output directory.

    Raises
    ------
    FileNotFoundError
        If the directory has no front; run ``rail-resched solve`` first.
    """
    path = run_dir / FRONT_FILE
    if not path.is_file():
        raise FileNotFoundError(f"{path} not found; run `rail-resched solve` first")
    payload: dict[str, object] = json.loads(path.read_text(encoding="utf-8"))
    return payload
