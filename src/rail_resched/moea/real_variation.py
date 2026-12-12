"""Simulated binary crossover and polynomial mutation for box-bounded real genomes.

Deb and Agrawal (1995) SBX in its bounded form, and Deb's polynomial mutation, written to
follow the same per-variable rules as pymoo so the ZDT comparison isolates the NSGA-II loop.
"""

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

FloatArray = NDArray[np.float64]
SWAP_PROBABILITY = 0.5
EPSILON = 1e-14


@dataclass(frozen=True)
class RealVariation:
    """SBX and polynomial mutation on ``[lower, upper]``.

    Attributes
    ----------
    lower, upper
        Variable bounds, shape ``(d,)``.
    crossover_probability
        Probability that a pair is recombined.
    crossover_eta, mutation_eta
        Distribution indices.
    variable_crossover_probability
        Probability that a variable of a recombined pair is crossed.
    mutation_probability
        Per-variable probability; ``None`` means ``1 / d``.
    """

    lower: FloatArray
    upper: FloatArray
    crossover_probability: float = 0.9
    crossover_eta: float = 15.0
    mutation_eta: float = 20.0
    variable_crossover_probability: float = 0.5
    mutation_probability: float | None = None

    def sample(self, rng: np.random.Generator, size: int) -> FloatArray:
        """Uniform random genomes inside the bounds."""
        return self.lower + rng.random((size, len(self.lower))) * (self.upper - self.lower)

    def offspring(self, rng: np.random.Generator, parents: NDArray[np.generic]) -> FloatArray:
        """Cross consecutive pairs, then mutate every child."""
        values = np.asarray(parents, dtype=np.float64)
        return self._mutate(rng, self._crossover(rng, values[0::2], values[1::2]))

    def _crossover(self, rng: np.random.Generator, a: FloatArray, b: FloatArray) -> FloatArray:
        pairs, dims = a.shape
        cross = (rng.random((pairs, 1)) < self.crossover_probability) & (
            rng.random((pairs, dims)) < self.variable_crossover_probability
        )
        cross &= np.abs(a - b) > EPSILON
        low, high = np.minimum(a, b), np.maximum(a, b)
        spread = np.where(cross, high - low, 1.0)
        u = rng.random((pairs, dims))
        first = 0.5 * (low + high - self._beta_q(u, 1 + 2 * (low - self.lower) / spread) * spread)
        second = 0.5 * (low + high + self._beta_q(u, 1 + 2 * (self.upper - high) / spread) * spread)
        first, second = (
            np.clip(first, self.lower, self.upper),
            np.clip(second, self.lower, self.upper),
        )
        swap = rng.random((pairs, dims)) < SWAP_PROBABILITY
        first, second = np.where(swap, second, first), np.where(swap, first, second)
        child_a, child_b = np.where(cross, first, a), np.where(cross, second, b)
        children = np.empty((2 * pairs, dims))
        children[0::2], children[1::2] = child_a, child_b
        return children

    def _beta_q(self, u: FloatArray, beta: FloatArray) -> FloatArray:
        exponent = 1.0 / (self.crossover_eta + 1.0)
        alpha = 2.0 - np.power(beta, -(self.crossover_eta + 1.0))
        inside = u <= 1.0 / alpha
        safe = np.where(inside, 1.0, 2.0 - u * alpha)
        return np.where(inside, np.power(u * alpha, exponent), np.power(1.0 / safe, exponent))

    def _mutate(self, rng: np.random.Generator, genomes: FloatArray) -> FloatArray:
        size, dims = genomes.shape
        probability = self.mutation_probability or 1.0 / dims
        mutate = rng.random((size, dims)) < probability
        span = self.upper - self.lower
        delta_low, delta_high = (genomes - self.lower) / span, (self.upper - genomes) / span
        u = rng.random((size, dims))
        power = 1.0 / (self.mutation_eta + 1.0)
        lower_half = u < SWAP_PROBABILITY
        low_value = 2 * u + (1 - 2 * u) * np.power(1 - delta_low, self.mutation_eta + 1)
        high_value = 2 * (1 - u) + 2 * (u - 0.5) * np.power(1 - delta_high, self.mutation_eta + 1)
        delta = np.where(
            lower_half, np.power(low_value, power) - 1, 1 - np.power(high_value, power)
        )
        mutated = np.clip(genomes + delta * span, self.lower, self.upper)
        return np.where(mutate, mutated, genomes)
