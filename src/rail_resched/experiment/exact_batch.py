"""Exact fronts for a list of instances, in parallel, with an optional enumeration check."""

import logging
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

import numpy as np

from rail_resched.exact.enumeration import MAX_TRAINS, enumerate_front
from rail_resched.exact.epsilon import epsilon_constraint_front
from rail_resched.experiment.analysis import write_csv
from rail_resched.experiment.records import exact_to_dict, save_json
from rail_resched.problem.instance import load_instance

LOGGER = logging.getLogger(__name__)
SUMMARY_FIELDS = (
    "instance",
    "proven",
    "solves",
    "time_limit_s",
    "seconds",
    "milp_matches_simulator",
    "enumeration_agrees",
)


def _solve_one(task: tuple[Path, Path, float, bool]) -> dict[str, Any]:
    path, out_dir, time_limit_s, check = task
    instance = load_instance(path)
    exact = epsilon_constraint_front(instance, time_limit_s)
    agrees = None
    if check and instance.n_trains <= MAX_TRAINS:
        agrees = bool(np.array_equal(enumerate_front(instance).objectives, exact.front.objectives))
    payload = exact_to_dict(path.stem, exact, agrees)
    save_json(payload, out_dir / f"{path.stem}.json")
    LOGGER.info(
        "%s: %d points, proven=%s, %d solves, %.1f s",
        path.stem,
        len(exact.front.objectives),
        exact.proven,
        exact.solves,
        exact.seconds,
    )
    return payload


def solve_exact_fronts(
    instances: list[Path], out_dir: Path, time_limit_s: float, jobs: int, check_enumeration: bool
) -> list[dict[str, Any]]:
    """Write ``<instance>.json`` per instance and ``summary.csv``; return the payloads."""
    tasks = [(path, out_dir, time_limit_s, check_enumeration) for path in instances]
    with ProcessPoolExecutor(max_workers=max(1, jobs)) as pool:
        payloads = list(pool.map(_solve_one, tasks))
    rows = [
        {key: p[key] for key in SUMMARY_FIELDS} | {"points": len(p["objectives"])} for p in payloads
    ]
    write_csv(rows, out_dir / "summary.csv")
    return payloads
