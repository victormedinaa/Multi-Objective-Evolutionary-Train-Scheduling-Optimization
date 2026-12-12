"""Validated run configuration loaded from YAML."""

from pathlib import Path

import yaml
from pydantic import BaseModel, ConfigDict, Field

from rail_resched.solvers.settings import SearchSettings


class RunConfig(BaseModel):
    """Parameters of one ``solve`` run.

    Attributes
    ----------
    seed
        Root seed from which all random generators of a run are derived.
    search
        Budget, population size and operator rates.
    exact_time_limit_s
        Time limit per MILP solve when the exact front is requested.
    """

    model_config = ConfigDict(frozen=True, extra="forbid")

    seed: int = Field(ge=0)
    search: SearchSettings
    exact_time_limit_s: float = Field(60.0, gt=0)


def load_yaml_model[M: BaseModel](model: type[M], path: Path) -> M:
    """Read a YAML file and validate it against ``model``.

    Raises
    ------
    FileNotFoundError
        If ``path`` does not exist.
    pydantic.ValidationError
        If the content does not match ``model``.
    """
    if not path.is_file():
        raise FileNotFoundError(f"configuration file not found: {path}")
    return model.model_validate(yaml.safe_load(path.read_text(encoding="utf-8")))


def load_config(path: Path) -> RunConfig:
    """Read and validate a :class:`RunConfig` YAML file."""
    return load_yaml_model(RunConfig, path)
