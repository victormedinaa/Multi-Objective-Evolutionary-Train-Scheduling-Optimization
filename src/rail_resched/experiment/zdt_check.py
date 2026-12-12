"""Validate the own NSGA-II core against pymoo's NSGA-II on ZDT1, ZDT2 and ZDT3.

Both use SBX (eta 15, pair probability 0.9, variable probability 0.5) and polynomial mutation
(eta 20, variable probability 1/d, every child) with the same population and budget. The final
populations' non-dominated points are scored with IGD+ against pymoo's analytic fronts and
with hypervolume at reference point (1.1, 1.1).
"""

import logging
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np
from numpy.typing import NDArray
from pydantic import BaseModel, ConfigDict, Field
from pymoo.algorithms.moo.nsga2 import NSGA2
from pymoo.operators.crossover.sbx import SBX
from pymoo.operators.mutation.pm import PM
from pymoo.optimize import minimize
from pymoo.problems import get_problem

from rail_resched.config import load_yaml_model
from rail_resched.evaluation.indicators import hypervolume, igd_plus
from rail_resched.evaluation.stats import a12, rank_sum_p
from rail_resched.experiment.analysis import write_csv
from rail_resched.moea.nsga2 import NSGA2Config, run_nsga2
from rail_resched.moea.real_variation import RealVariation
from rail_resched.moea.zdt import Zdt, ZdtName
from rail_resched.pareto import non_dominated_mask
from rail_resched.runmeta import write_run_metadata

LOGGER = logging.getLogger(__name__)
REFERENCE_POINT = np.array([1.1, 1.1])
FRONT_POINTS = 1000
SEED_BOUND = 2**31 - 1


class ZdtCheckConfig(BaseModel):
    """Problems, dimensions, budget and number of runs."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    problems: list[ZdtName] = Field(min_length=1)
    dimensions: int = Field(gt=1)
    population_size: int = Field(gt=1, multiple_of=2)
    generations: int = Field(gt=0)
    runs: int = Field(gt=1)
    seed: int = Field(ge=0)


@dataclass(frozen=True)
class ZdtRun:
    """One run's indicators."""

    problem: str
    implementation: str
    run: int
    igd_plus: float
    hypervolume: float


def _own(problem: Zdt, config: ZdtCheckConfig, seed: int) -> NDArray[np.float64]:
    population = run_nsga2(
        problem,
        RealVariation(problem.lower, problem.upper),
        NSGA2Config(config.population_size, config.population_size * config.generations),
        np.random.default_rng(seed),
    )
    return population.evaluation.objectives


def _pymoo(problem: Zdt, config: ZdtCheckConfig, seed: int) -> NDArray[np.float64]:
    algorithm = NSGA2(
        pop_size=config.population_size,
        crossover=SBX(prob=0.9, eta=15, prob_var=0.5),
        mutation=PM(prob=1.0, eta=20),
        eliminate_duplicates=False,
    )
    result = minimize(
        get_problem(problem.name, n_var=problem.dimensions),
        algorithm,
        ("n_gen", config.generations),
        seed=seed,
        verbose=False,
    )
    return np.asarray(result.pop.get("F"), dtype=np.float64)


def _one_run(task: tuple[ZdtCheckConfig, ZdtName, str, int]) -> ZdtRun:
    config, name, implementation, run = task
    problem = Zdt(name, config.dimensions)
    seed = int(
        np.random.default_rng([config.seed, config.problems.index(name), run]).integers(SEED_BOUND)
    )
    points = (_own if implementation == "own" else _pymoo)(problem, config, seed)
    points = points[non_dominated_mask(points)]
    front = get_problem(name, n_var=config.dimensions).pareto_front(FRONT_POINTS)
    return ZdtRun(
        name, implementation, run, igd_plus(points, front), hypervolume(points, REFERENCE_POINT)
    )


def run_zdt_check(config_path: Path, out_dir: Path, jobs: int) -> list[ZdtRun]:
    """Run every (problem, implementation, run) and write ``runs.csv`` and ``summary.md``.

    Each run of both implementations uses the same seed, so run ``k`` of each starts from the
    same root seed but not the same initial population.
    """
    config = load_yaml_model(ZdtCheckConfig, config_path)
    write_run_metadata(config, config.seed, out_dir)
    tasks = [
        (config, p, impl, r)
        for p in config.problems
        for impl in ("own", "pymoo")
        for r in range(config.runs)
    ]
    with ProcessPoolExecutor(max_workers=max(1, jobs)) as pool:
        results = list(pool.map(_one_run, tasks))
    write_csv([asdict(r) for r in results], out_dir / "runs.csv")
    (out_dir / "summary.md").write_text(_summary(config, results), encoding="utf-8")
    return results


def _summary(config: ZdtCheckConfig, results: list[ZdtRun]) -> str:
    lines = [
        f"{config.runs} runs per cell, population {config.population_size}, "
        f"{config.generations} generations, {config.dimensions} variables. "
        "A12 = P(own IGD+ > pymoo IGD+).",
        "",
        "| Problem | Own IGD+ | pymoo IGD+ | Own HV | pymoo HV | rank-sum p (IGD+) | A12 |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for name in config.problems:
        own = [r for r in results if r.problem == name and r.implementation == "own"]
        ref = [r for r in results if r.problem == name and r.implementation == "pymoo"]
        own_igd, ref_igd = [r.igd_plus for r in own], [r.igd_plus for r in ref]
        lines.append(
            f"| {name} | {_pm(own_igd)} | {_pm(ref_igd)} | {_pm([r.hypervolume for r in own])} | "
            f"{_pm([r.hypervolume for r in ref])} | {rank_sum_p(own_igd, ref_igd):.2g} | "
            f"{a12(own_igd, ref_igd):.2f} |"
        )
    return "\n".join(lines) + "\n"


def _pm(values: list[float]) -> str:
    return f"{np.mean(values):.4f} ± {np.std(values, ddof=1):.4f}"
