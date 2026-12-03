"""Validated run configuration loaded from YAML."""

from pathlib import Path

import yaml
from pydantic import BaseModel, ConfigDict, Field


class RunConfig(BaseModel):
    """Parameters shared by every optimisation run.

    Attributes
    ----------
    seed
        Root seed from which all random generators of a run are derived.
    population_size
        Number of individuals per generation.
    generations
        Number of generations to evolve.
    """

    model_config = ConfigDict(frozen=True, extra="forbid")

    seed: int = Field(ge=0)
    population_size: int = Field(gt=1)
    generations: int = Field(gt=0)


def load_config(path: Path) -> RunConfig:
    """Read and validate a YAML run configuration.

    Raises
    ------
    FileNotFoundError
        If ``path`` does not exist.
    pydantic.ValidationError
        If the file content does not match :class:`RunConfig`.
    """
    if not path.is_file():
        raise FileNotFoundError(f"configuration file not found: {path}")
    return RunConfig.model_validate(yaml.safe_load(path.read_text(encoding="utf-8")))
