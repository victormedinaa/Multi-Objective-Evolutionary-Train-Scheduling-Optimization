"""Rank-sum and sign tests, Holm correction and the Vargha-Delaney A12 effect size."""

from collections.abc import Sequence

import numpy as np
from scipy.stats import binomtest, mannwhitneyu


def a12(first: Sequence[float], second: Sequence[float]) -> float:
    """Probability that a draw from ``first`` exceeds one from ``second``, ties counted half.

    Vargha and Delaney (2000). With a minimised indicator such as IGD+, ``a12(other, nsga2)``
    above 0.5 means NSGA-II tends to be better.
    """
    x = np.asarray(first, dtype=np.float64)[:, None]
    y = np.asarray(second, dtype=np.float64)[None, :]
    return float(((x > y).sum() + 0.5 * (x == y).sum()) / (x.size * y.size))


def rank_sum_p(first: Sequence[float], second: Sequence[float]) -> float:
    """Two-sided Wilcoxon rank-sum (Mann-Whitney U) p-value; 1.0 when both samples are constant
    and equal."""
    x, y = np.asarray(first, dtype=np.float64), np.asarray(second, dtype=np.float64)
    if np.ptp(np.concatenate([x, y])) == 0:
        return 1.0
    return float(mannwhitneyu(x, y, alternative="two-sided").pvalue)


def sign_test_p(sample: Sequence[float], constant: float) -> float:
    """Two-sided exact sign test of ``sample`` against a single fixed value.

    For a deterministic algorithm that yields one value: each run of the stochastic algorithm is
    one observation, the constant is not a sample. Runs equal to the constant are dropped; the
    p-value is 1.0 when every run equals it.
    """
    x = np.asarray(sample, dtype=np.float64)
    above = int((x > constant).sum())
    below = int((x < constant).sum())
    if above + below == 0:
        return 1.0
    return float(binomtest(above, above + below, 0.5).pvalue)


def holm(p_values: Sequence[float]) -> list[float]:
    """Holm-Bonferroni adjusted p-values, in the input order, capped at 1."""
    p = np.asarray(p_values, dtype=np.float64)
    order = np.argsort(p, kind="stable")
    scaled = p[order] * (len(p) - np.arange(len(p)))
    adjusted = np.minimum(np.maximum.accumulate(scaled), 1.0)
    result = np.empty_like(p)
    result[order] = adjusted
    return result.tolist()
