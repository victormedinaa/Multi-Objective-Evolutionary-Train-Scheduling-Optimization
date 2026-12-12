"""JSON records of algorithm runs and exact fronts."""

import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import numpy as np
from numpy.typing import NDArray

from rail_resched.exact.enumeration import Front
from rail_resched.exact.epsilon import ExactFront
from rail_resched.rt.store import atomic_write


@dataclass(frozen=True)
class RunRecord:
    """One algorithm run on one instance.

    Attributes
    ----------
    instance, algorithm, run
        Identify the run.
    seed_key
        ``(root seed, instance index, algorithm index, run)`` used to spawn the generator.
    evaluations
        Evaluations used.
    seconds
        Wall time.
    objectives
        Final archive, one ``[f1, f2, f3]`` per point.
    genomes
        One genome per archive point (order then cancellation bits).
    history
        ``[evaluations, archive]`` after every evaluation batch.
    """

    instance: str
    algorithm: str
    run: int
    seed_key: list[int]
    evaluations: int
    seconds: float
    objectives: list[list[int]]
    genomes: list[list[int]]
    history: list[tuple[int, list[list[int]]]]


def save_json(payload: dict[str, Any], path: Path) -> None:
    """Write indented JSON atomically."""
    atomic_write(path, (json.dumps(payload, indent=1) + "\n").encode("utf-8"))


def save_run(record: RunRecord, path: Path) -> None:
    """Write a run record."""
    save_json(asdict(record), path)


def load_run(path: Path) -> RunRecord:
    """Read a run record written by :func:`save_run`."""
    payload = json.loads(path.read_text(encoding="utf-8"))
    payload["history"] = [(int(e), points) for e, points in payload["history"]]
    return RunRecord(**payload)


def exact_to_dict(name: str, exact: ExactFront, enumeration_agrees: bool | None) -> dict[str, Any]:
    """JSON form of an exact front, with its proof status and solve statistics."""
    return {
        "instance": name,
        "method": "epsilon-constraint MILP (HiGHS)",
        "proven": exact.proven,
        "solves": exact.solves,
        "time_limit_s": exact.time_limit_s,
        "seconds": round(exact.seconds, 3),
        "milp_matches_simulator": exact.milp_matches_simulator,
        "enumeration_agrees": enumeration_agrees,
        "objectives": exact.front.objectives.tolist(),
        "order": exact.front.order.tolist(),
        "cancelled": exact.front.cancelled.astype(int).tolist(),
    }


@dataclass(frozen=True, eq=False)
class StoredFront:
    """An exact front read back from disk."""

    proven: bool
    front: Front


def load_exact(path: Path) -> StoredFront:
    """Read an exact front written from :func:`exact_to_dict`.

    Raises
    ------
    FileNotFoundError
        If ``path`` does not exist; run ``rail-resched exact`` first.
    """
    if not path.is_file():
        raise FileNotFoundError(f"exact front not found: {path}; run `rail-resched exact` first")
    payload = json.loads(path.read_text(encoding="utf-8"))
    front = Front(
        np.array(payload["objectives"], dtype=np.int64),
        np.array(payload["order"], dtype=np.int64),
        np.array(payload["cancelled"], dtype=bool),
    )
    return StoredFront(bool(payload["proven"]), front)


def as_points(rows: list[list[int]]) -> NDArray[np.float64]:
    """Objective rows as a float array of shape ``(m, 3)``."""
    return np.array(rows, dtype=np.float64).reshape(-1, 3)
