"""Algorithm registry: the names used in configs and result files."""

from typing import Protocol

import numpy as np

from rail_resched.problem.instance import Instance
from rail_resched.solvers.archive import ArchivingProblem
from rail_resched.solvers.pymoo_adapter import pymoo_nsga2, pymoo_nsga3
from rail_resched.solvers.rules import earliest_ready_first, first_come_first_served
from rail_resched.solvers.search import own_nsga2, random_search
from rail_resched.solvers.settings import SearchSettings


class Solver(Protocol):
    """Runs on one instance and reports every evaluation through ``archive``."""

    def __call__(
        self,
        instance: Instance,
        archive: ArchivingProblem,
        settings: SearchSettings,
        rng: np.random.Generator,
    ) -> None:
        """Search within ``settings.max_evaluations`` evaluations."""
        ...


SOLVERS: dict[str, Solver] = {
    "fcfs": first_come_first_served,
    "priority": earliest_ready_first,
    "random": random_search,
    "nsga2": own_nsga2,
    "pymoo_nsga2": pymoo_nsga2,
    "pymoo_nsga3": pymoo_nsga3,
}
DETERMINISTIC = frozenset({"fcfs", "priority"})


def get_solver(name: str) -> Solver:
    """Look up a solver by name.

    Raises
    ------
    KeyError
        If the name is unknown; the message lists the known names.
    """
    if name not in SOLVERS:
        raise KeyError(f"unknown algorithm {name!r}; choose from {sorted(SOLVERS)}")
    return SOLVERS[name]
