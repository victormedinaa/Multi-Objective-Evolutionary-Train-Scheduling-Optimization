"""Variation for the rescheduling genome: a dispatch order followed by cancellation bits.

The order part uses partially mapped crossover (PMX, Goldberg and Lingle 1985) and inversion
mutation; the bits use uniform crossover and independent bit-flip. A genome of ``n`` trains has
``2n`` integer genes: a permutation of ``0..n-1`` and ``n`` values in ``{0, 1}``.
"""

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

IntArray = NDArray[np.int64]
UNIFORM_SWAP = 0.5


def pmx(rng: np.random.Generator, first: IntArray, second: IntArray) -> tuple[IntArray, IntArray]:
    """Partially mapped crossover of two permutations of equal length.

    Each child takes the other parent's segment ``[cut_a, cut_b)`` and keeps its own genes
    elsewhere, resolving duplicates through the segment's mapping.
    """
    n = len(first)
    cut_a, cut_b = np.sort(rng.choice(n + 1, size=2, replace=False))
    return _pmx_child(first, second, cut_a, cut_b), _pmx_child(second, first, cut_a, cut_b)


def _pmx_child(base: IntArray, donor: IntArray, cut_a: int, cut_b: int) -> IntArray:
    child = base.copy()
    child[cut_a:cut_b] = donor[cut_a:cut_b]
    mapping = dict(zip(donor[cut_a:cut_b].tolist(), base[cut_a:cut_b].tolist(), strict=True))
    for index in [*range(cut_a), *range(cut_b, len(base))]:
        gene = int(base[index])
        while gene in mapping:
            gene = mapping[gene]
        child[index] = gene
    return child


def invert(rng: np.random.Generator, permutation: IntArray) -> IntArray:
    """Reverse a random contiguous segment."""
    n = len(permutation)
    start, stop = np.sort(rng.choice(n + 1, size=2, replace=False))
    mutated = permutation.copy()
    mutated[start:stop] = mutated[start:stop][::-1]
    return mutated


@dataclass(frozen=True)
class PermutationFlagsVariation:
    """Sampling and variation of ``(order, cancellation bits)`` genomes.

    Attributes
    ----------
    n
        Number of trains.
    crossover_probability
        Probability that a pair is recombined (PMX on orders, uniform on bits).
    inversion_probability
        Probability that a child's order is inverted.
    flip_probability
        Per-bit flip probability; ``None`` means ``1 / n``.
    cancel_probability
        Probability that a bit is set in a sampled genome; ``None`` means ``1 / n``.
    seed_genomes
        Genomes placed first in every sample, for example dispatching-rule decisions.
    """

    n: int
    crossover_probability: float = 0.9
    inversion_probability: float = 0.3
    flip_probability: float | None = None
    cancel_probability: float | None = None
    seed_genomes: tuple[tuple[int, ...], ...] = ()

    def sample(self, rng: np.random.Generator, size: int) -> IntArray:
        """The seed genomes (at most ``size``), then random orders and Bernoulli bits."""
        seeds = np.array(self.seed_genomes[:size], dtype=np.int64).reshape(-1, 2 * self.n)
        count = size - len(seeds)
        orders = rng.permuted(np.tile(np.arange(self.n, dtype=np.int64), (count, 1)), axis=1)
        probability = self.cancel_probability or 1.0 / self.n
        bits = (rng.random((count, self.n)) < probability).astype(np.int64)
        return np.vstack([seeds, np.hstack([orders, bits])])

    def offspring(self, rng: np.random.Generator, parents: NDArray[np.generic]) -> IntArray:
        """Recombine consecutive pairs, then mutate every child."""
        return self.mutate(rng, self.recombine(rng, parents))

    def recombine(self, rng: np.random.Generator, parents: NDArray[np.generic]) -> IntArray:
        """Cross rows ``2k`` and ``2k + 1`` with probability ``crossover_probability``."""
        genomes = np.asarray(parents, dtype=np.int64)
        children = genomes.copy()
        for pair in range(0, len(genomes) - 1, 2):
            if rng.random() < self.crossover_probability:
                children[pair], children[pair + 1] = self._cross(
                    rng, genomes[pair], genomes[pair + 1]
                )
        return children

    def _cross(
        self, rng: np.random.Generator, first: IntArray, second: IntArray
    ) -> tuple[IntArray, IntArray]:
        n = self.n
        order_a, order_b = pmx(rng, first[:n], second[:n])
        swap = rng.random(n) < UNIFORM_SWAP
        bits_a = np.where(swap, second[n:], first[n:])
        bits_b = np.where(swap, first[n:], second[n:])
        return np.concatenate([order_a, bits_a]), np.concatenate([order_b, bits_b])

    def mutate(self, rng: np.random.Generator, genomes: IntArray) -> IntArray:
        """Invert orders and flip bits of a copy of ``genomes``."""
        genomes = genomes.copy()
        n = self.n
        for row in np.flatnonzero(rng.random(len(genomes)) < self.inversion_probability):
            genomes[row, :n] = invert(rng, genomes[row, :n])
        probability = self.flip_probability or 1.0 / n
        flips = rng.random((len(genomes), n)) < probability
        genomes[:, n:] = np.where(flips, 1 - genomes[:, n:], genomes[:, n:])
        return genomes
