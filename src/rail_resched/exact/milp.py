"""Position-based MILP of ``docs/model.md`` solved with HiGHS through highspy.

highspy is an optional dependency (``uv sync --extra exact``); importing this module without it
raises :class:`MissingSolverError` with that hint.
"""

import time
from dataclasses import dataclass
from importlib import import_module
from types import ModuleType
from typing import Any

import numpy as np
from numpy.typing import NDArray

from rail_resched.problem.instance import Instance

HORIZON_SLACK_MIN = 60
BINARY_THRESHOLD = 0.5


class MissingSolverError(ImportError):
    """Raised when highspy is not installed."""


def load_highspy() -> ModuleType:
    """Import highspy or fail with the install hint.

    Raises
    ------
    MissingSolverError
        If highspy is not importable.
    """
    try:
        return import_module("highspy")
    except ImportError as error:
        raise MissingSolverError(
            "the exact front needs highspy; install it with `uv sync --extra exact`"
        ) from error


@dataclass(frozen=True)
class SolveResult:
    """One MILP solve.

    Attributes
    ----------
    optimal
        Whether HiGHS proved optimality.
    status
        HiGHS model status string.
    order
        Shape ``(n,)``. Running trains by position, then cancelled trains.
    cancelled
        Shape ``(n,)``.
    objectives
        ``(f1, f2, f3)`` read from the MILP variables, rounded to integers.
    seconds
        Solver wall time.
    """

    optimal: bool
    status: str
    order: NDArray[np.int64]
    cancelled: NDArray[np.bool_]
    objectives: tuple[int, int, int]
    seconds: float


def horizon_bound(instance: Instance) -> float:
    """Upper bound in minutes on every time of an earliest schedule, used as big-M.

    Each disruption can push every later event back by at most its length, and each train adds
    at most one headway per event and one turnaround at the terminal.
    """
    n, sections = instance.n_trains, instance.n_sections
    infra = instance.infrastructure
    latest_event = max(
        [int(instance.scheduled_arrival.max())] + [b.end_min for b in instance.blockages]
    )
    disruption = sum(d.minutes for d in instance.delays) + sum(
        b.end_min - b.start_min for b in instance.blockages
    )
    per_train = 2 * (sections + 1) * infra.headway_min + infra.turnaround_min
    journey = int((instance.min_run.sum(axis=1) + instance.min_dwell.sum(axis=1)).max())
    return float(latest_event + disruption + n * per_train + journey + HORIZON_SLACK_MIN)


class EpsilonModel:
    """The MILP with right-hand sides ``eps2`` (cancellations) and ``eps3`` (reordered pairs).

    Lateness is attached to positions rather than trains, which needs passenger weights that
    depend on the station only (true for the uniform default). The objective is
    ``f1 + (f2 + f3) / (K + 1)`` with ``K = n + n (n - 1) / 2``. Because ``f1``
    is an integer, this returns the lexicographic optimum (``f1`` first), which is non-dominated.
    """

    def __init__(self, instance: Instance, time_limit_s: float) -> None:
        if not (instance.weights == instance.weights[0]).all():
            raise ValueError("the MILP needs passenger weights that depend on the station only")
        self._highspy = load_highspy()
        self.instance = instance
        self.highs = self._highspy.Highs()
        for option, value in (
            ("output_flag", False),
            ("time_limit", float(time_limit_s)),
            ("mip_rel_gap", 0.0),
            ("threads", 1),
            ("random_seed", 0),
        ):
            self.highs.setOptionValue(option, value)
        self._build()

    def solve(self, eps2: int, eps3: int) -> SolveResult:
        """Solve with ``f2 <= eps2`` and ``f3 <= eps3``."""
        infinity = self._highspy.kHighsInf
        self.highs.changeRowBounds(self._cancel_row, -infinity, float(eps2))
        self.highs.changeRowBounds(self._reorder_row, -infinity, float(eps3))
        started = time.perf_counter()
        self.highs.minimize(self._objective)
        seconds = time.perf_counter() - started
        status = self.highs.getModelStatus()
        optimal = status == self._highspy.HighsModelStatus.kOptimal
        return self._read(optimal, self.highs.modelStatusToString(status), seconds)

    def _build(self) -> None:
        inst, h = self.instance, self.highs
        n, sections = inst.n_trains, inst.n_sections
        big_m = horizon_bound(inst)
        self.x = [[h.addBinary() for _ in range(n)] for _ in range(n)]
        self.z = [h.addBinary() for _ in range(n)]
        self.dep = [[h.addVariable(lb=0.0, ub=big_m) for _ in range(sections)] for _ in range(n)]
        self.arr = [
            [h.addVariable(lb=0.0, ub=big_m) for _ in range(sections + 1)] for _ in range(n)
        ]
        self.lateness = [[h.addVariable(lb=0.0) for _ in range(sections + 1)] for _ in range(n)]
        self._assignment_constraints()
        self._timing_constraints()
        self._blockage_constraints(big_m)
        self._lateness_constraints(big_m)
        self._objectives()

    def _assignment_constraints(self) -> None:
        h, n = self.highs, self.instance.n_trains
        for i in range(n):
            h.addConstr(h.qsum(self.x[i]) + self.z[i] == 1)
        for q in range(n):
            h.addConstr(h.qsum(self.x[i][q] for i in range(n)) <= 1)
        for q in range(n - 1):
            h.addConstr(
                h.qsum(self.x[i][q + 1] for i in range(n)) - h.qsum(self.x[i][q] for i in range(n))
                <= 0
            )

    def _per_position(self, q: int, values: NDArray[np.int64]) -> Any:
        return self.highs.qsum(
            float(values[i]) * self.x[i][q] for i in range(self.instance.n_trains)
        )

    def _timing_constraints(self) -> None:
        inst, h = self.instance, self.highs
        n, sections = inst.n_trains, inst.n_sections
        headway = float(inst.infrastructure.headway_min)
        earliest, run, dwell = inst.earliest_departure, inst.min_run, inst.min_dwell
        for q in range(n):
            for s in range(sections):
                h.addConstr(self.dep[q][s] - self._per_position(q, earliest[:, s]) >= 0)
                h.addConstr(
                    self.arr[q][s + 1] - self.dep[q][s] - self._per_position(q, run[:, s]) >= 0
                )
                if s > 0:
                    h.addConstr(
                        self.dep[q][s] - self.arr[q][s] - self._per_position(q, dwell[:, s]) >= 0
                    )
            if q == 0:
                continue
            for s in range(sections):
                h.addConstr(self.dep[q][s] - self.dep[q - 1][s] >= headway)
            for s in range(1, sections + 1):
                h.addConstr(self.arr[q][s] - self.arr[q - 1][s] >= headway)
        platforms = inst.infrastructure.terminal_platforms
        for q in range(platforms, n):
            h.addConstr(
                self.arr[q][sections] - self.arr[q - platforms][sections]
                >= float(inst.infrastructure.turnaround_min)
            )

    def _blockage_constraints(self, big_m: float) -> None:
        h = self.highs
        for blockage in self.instance.blockages:
            for q in range(self.instance.n_trains):
                after = h.addBinary()
                h.addConstr(
                    self.arr[q][blockage.section] - big_m * after <= float(blockage.start_min)
                )
                h.addConstr(
                    self.dep[q][blockage.section - 1] - big_m * after
                    >= float(blockage.end_min) - big_m
                )

    def _lateness_constraints(self, big_m: float) -> None:
        """Lateness per position: ``L_qs >= A_qs - a_(train at q) s`` when ``q`` is occupied."""
        inst, h = self.instance, self.highs
        for q in range(inst.n_trains):
            occupied = h.qsum(self.x[i][q] for i in range(inst.n_trains))
            for s in range(1, inst.n_sections + 1):
                scheduled = self._per_position(q, inst.scheduled_arrival[:, s])
                h.addConstr(
                    self.lateness[q][s] - self.arr[q][s] + scheduled - big_m * occupied >= -big_m
                )

    def _objectives(self) -> None:
        inst, h = self.instance, self.highs
        n = inst.n_trains
        stranded = inst.cancellation_penalty_min * inst.weights.sum(axis=1)
        self.f1 = h.qsum(
            float(inst.weights[0, s - 1]) * self.lateness[q][s]
            for q in range(n)
            for s in range(1, inst.n_sections + 1)
        ) + h.qsum(float(stranded[i]) * self.z[i] for i in range(n))
        self.f2 = h.qsum(self.z)
        position = [h.qsum(float(q + 1) * self.x[i][q] for q in range(n)) for i in range(n)]
        self.pairs = {}
        for i in range(n):
            for j in range(i + 1, n):
                u = h.addBinary()
                h.addConstr(n * u - position[i] + position[j] + n * self.z[j] >= 0)
                self.pairs[i, j] = u
        self.f3 = h.qsum(self.pairs.values())
        self._cancel_row = h.addConstr(self.f2 <= float(n)).index
        self._reorder_row = h.addConstr(self.f3 <= float(inst.max_kendall)).index
        self._objective = self.f1 + (self.f2 + self.f3) * (1.0 / (n + inst.max_kendall + 1))

    def _read(self, optimal: bool, status: str, seconds: float) -> SolveResult:
        n = self.instance.n_trains
        if not optimal:
            empty = np.arange(n, dtype=np.int64)
            return SolveResult(False, status, empty, np.zeros(n, dtype=bool), (0, 0, 0), seconds)
        x = np.array([[self.highs.val(var) for var in row] for row in self.x]) > BINARY_THRESHOLD
        cancelled = np.array([self.highs.val(var) for var in self.z]) > BINARY_THRESHOLD
        by_position = [int(np.flatnonzero(x[:, q])[0]) for q in range(n) if x[:, q].any()]
        order = np.array(by_position + list(np.flatnonzero(cancelled)), dtype=np.int64)
        f1, f2, f3 = (round(self.highs.val(f)) for f in (self.f1, self.f2, self.f3))
        return SolveResult(optimal, status, order, cancelled, (f1, f2, f3), seconds)
