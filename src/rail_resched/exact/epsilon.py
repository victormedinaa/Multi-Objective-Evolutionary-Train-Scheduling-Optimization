"""Complete exact front by the epsilon-constraint method over integer objectives.

See ``docs/model.md`` for why the descending ``eps3`` loop finds every non-dominated point.
Every MILP solution is replayed through the simulator; the front uses the simulator's values
and records whether the MILP agreed on all of them.
"""

import logging
import time
from dataclasses import dataclass

import numpy as np

from rail_resched.exact.enumeration import Front
from rail_resched.exact.milp import EpsilonModel, SolveResult
from rail_resched.pareto import unique_front
from rail_resched.problem.instance import Instance
from rail_resched.problem.objectives import evaluate

LOGGER = logging.getLogger(__name__)


@dataclass(frozen=True, eq=False)
class ExactFront:
    """Result of the epsilon-constraint loop.

    Attributes
    ----------
    front
        Non-dominated points with one decision each.
    proven
        ``False`` if any solve ended without proven optimality; the front is then not exact.
    solves
        Number of MILP solves.
    time_limit_s
        Time limit per solve.
    seconds
        Total wall time.
    milp_matches_simulator
        Whether the MILP objective values equal the simulator's for every solution.
    """

    front: Front
    proven: bool
    solves: int
    time_limit_s: float
    seconds: float
    milp_matches_simulator: bool


def epsilon_constraint_front(instance: Instance, time_limit_s: float) -> ExactFront:
    """Solve the MILP over the epsilon grid and return the exact front."""
    started = time.perf_counter()
    model = EpsilonModel(instance, time_limit_s)
    results: list[SolveResult] = []
    for eps2 in range(instance.n_trains + 1):
        results += _descend_reorderings(model, eps2, instance.max_kendall)
    proven = all(result.optimal for result in results)
    solved = [result for result in results if result.optimal]
    order = np.array([r.order for r in solved], dtype=np.int64).reshape(-1, instance.n_trains)
    cancelled = np.array([r.cancelled for r in solved], dtype=bool).reshape(order.shape)
    simulated = evaluate(instance, order, cancelled)
    milp = np.array([r.objectives for r in solved], dtype=np.int64).reshape(-1, 3)
    matches = bool(np.array_equal(simulated, milp))
    if not matches:
        LOGGER.error("%s: MILP objectives differ from the simulator", instance.name)
    points, index = unique_front(simulated)
    return ExactFront(
        front=Front(points, order[index], cancelled[index]),
        proven=proven,
        solves=len(results),
        time_limit_s=time_limit_s,
        seconds=time.perf_counter() - started,
        milp_matches_simulator=matches,
    )


def _descend_reorderings(model: EpsilonModel, eps2: int, max_eps3: int) -> list[SolveResult]:
    results = []
    eps3 = max_eps3
    while eps3 >= 0:
        result = model.solve(eps2, eps3)
        results.append(result)
        if not result.optimal:
            LOGGER.warning("solve (%d, %d) ended with %s", eps2, eps3, result.status)
            break
        eps3 = result.objectives[2] - 1
    return results
