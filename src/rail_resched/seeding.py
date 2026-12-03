"""Deterministic random generators."""

import numpy as np


def spawn_generators(seed: int, count: int) -> list[np.random.Generator]:
    """Create independent generators from one root seed.

    Parameters
    ----------
    seed
        Non-negative root seed.
    count
        Number of generators to create.

    Returns
    -------
    list of numpy.random.Generator
        Statistically independent streams; the same ``seed`` always yields the same streams.
    """
    return [np.random.default_rng(child) for child in np.random.SeedSequence(seed).spawn(count)]
