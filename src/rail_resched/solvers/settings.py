"""Search settings shared by every stochastic algorithm."""

from pydantic import BaseModel, ConfigDict, Field


class SearchSettings(BaseModel):
    """Evaluation budget, population size and operator rates.

    Attributes
    ----------
    max_evaluations
        Budget per run, initial population included.
    population_size
        Population of the evolutionary algorithms and batch size of random search.
    crossover_probability
        Probability that a pair is recombined.
    inversion_probability
        Probability that a child's order is inverted.
    flip_probability
        Per-bit flip probability; ``None`` means ``1 / n``.
    cancel_probability
        Probability of a cancellation bit in a sampled genome; ``None`` means ``1 / n``.
    seed_with_rules
        Put the first-come-first-served and earliest-ready-first decisions in the initial
        population (and in the first batch of random search).
    """

    model_config = ConfigDict(frozen=True, extra="forbid")

    max_evaluations: int = Field(gt=0)
    population_size: int = Field(gt=1, multiple_of=2)
    crossover_probability: float = Field(0.9, ge=0, le=1)
    inversion_probability: float = Field(0.3, ge=0, le=1)
    flip_probability: float | None = Field(None, gt=0, le=1)
    cancel_probability: float | None = Field(None, gt=0, le=1)
    seed_with_rules: bool = False
