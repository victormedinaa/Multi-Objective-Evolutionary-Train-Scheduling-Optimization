"""Hypervolume, IGD+ and the normalisation used for every result table.

IGD+ follows Ishibuchi et al. (2015): the distance from a reference point ``z`` to a solution
``a`` counts only the objectives in which ``a`` is worse, ``sqrt(sum(max(a - z, 0)^2))``.
"""

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from rail_resched.pareto import non_dominated_mask

FloatArray = NDArray[np.float64]
REFERENCE_OFFSET = 1.1


def hypervolume(points: FloatArray, reference: FloatArray) -> float:
    """Volume dominated by ``points`` (shape ``(m, k)``) and bounded by ``reference``.

    Exact, by slicing along the last objective (hypervolume by slicing objectives). Points
    that do not strictly dominate the reference contribute nothing.
    """
    inside = points[(points < reference).all(axis=1)]
    if len(inside) == 0:
        return 0.0
    front = np.unique(inside[non_dominated_mask(inside)], axis=0)
    return _slice_volume(front, reference)


def _slice_volume(front: FloatArray, reference: FloatArray) -> float:
    if front.shape[1] == 1:
        return float(reference[0] - front[:, 0].min())
    order = np.argsort(front[:, -1], kind="stable")
    levels = front[order, -1]
    upper = np.append(levels[1:], reference[-1])
    volume = 0.0
    for k in range(len(order)):
        height = upper[k] - levels[k]
        if height > 0:
            volume += height * _slice_volume(front[order[: k + 1], :-1], reference[:-1])
    return volume


def igd_plus(points: FloatArray, reference_front: FloatArray) -> float:
    """Mean over the reference front of the IGD+ distance to the nearest solution in ``points``."""
    if len(points) == 0:
        return float("inf")
    worse = np.clip(points[None, :, :] - reference_front[:, None, :], 0.0, None)
    return float(np.sqrt((worse**2).sum(axis=2)).min(axis=1).mean())


@dataclass(frozen=True)
class Normaliser:
    """Affine map sending the reference front's ideal point to 0 and its nadir point to 1.

    Only objectives with a positive range on the reference front are kept. An objective whose
    ideal equals its nadir is dropped, so it contributes 0 to IGD+ distances and is not an axis
    of the hypervolume; a solution that is worse than the front only in such an objective is
    therefore not penalised by either indicator. Every kept value is a fraction of the front's
    own range, which makes indicators comparable across instances and unchanged when an
    objective is rescaled, for example from minutes to 12 s units. A single-point front keeps
    no objective at all.
    """

    ideal: FloatArray
    nadir: FloatArray

    @classmethod
    def from_front(cls, front: FloatArray) -> "Normaliser":
        """Use the ideal and nadir points of ``front``."""
        return cls(front.min(axis=0), front.max(axis=0))

    @property
    def kept(self) -> NDArray[np.bool_]:
        """Mask of the objectives with ``nadir > ideal``, shape ``(k,)``."""
        return np.asarray(self.nadir > self.ideal)

    def __call__(self, points: FloatArray) -> FloatArray:
        """Normalise points of shape ``(m, k)`` to shape ``(m, kept.sum())``."""
        kept = self.kept
        return (points[:, kept] - self.ideal[kept]) / (self.nadir[kept] - self.ideal[kept])

    @property
    def reference(self) -> FloatArray:
        """Fixed hypervolume reference point, 1.1 in every kept normalised objective."""
        return np.full(int(self.kept.sum()), REFERENCE_OFFSET)


def normalised_igd_plus(points: FloatArray, reference_front: FloatArray) -> float:
    """IGD+ of ``points`` in the space normalised by ``reference_front``; NaN for a single point."""
    normalise = Normaliser.from_front(reference_front)
    if not normalise.kept.any():
        return float("nan")
    return igd_plus(normalise(points), normalise(reference_front))


@dataclass(frozen=True)
class FrontScores:
    """Indicators of an approximation against a reference front.

    ``igd_plus`` and ``hv_ratio`` are NaN when the reference front is a single point, because
    no objective then has a range to normalise by.
    """

    igd_plus: float
    hv_ratio: float
    found_fraction: float


def score(points: FloatArray, reference_front: FloatArray) -> FrontScores:
    """IGD+ and hypervolume ratio in normalised space, and the fraction of reference points hit.

    Both indicators use :class:`Normaliser` built from ``reference_front``: the exact front on
    small instances, the union front of the grid on larger ones. The hypervolume ratio is
    ``HV(points) / HV(reference_front)`` with the reference point at 1.1 in normalised space; it
    equals 1 when the reference front is found.
    """
    found = {tuple(p) for p in points.tolist()}
    hits = sum(tuple(p) in found for p in reference_front.tolist())
    found_fraction = hits / len(reference_front)
    normalise = Normaliser.from_front(reference_front)
    if not normalise.kept.any():
        return FrontScores(float("nan"), float("nan"), found_fraction)
    approx, reference = normalise(points), normalise(reference_front)
    return FrontScores(
        igd_plus=igd_plus(approx, reference),
        hv_ratio=hypervolume(approx, normalise.reference)
        / hypervolume(reference, normalise.reference),
        found_fraction=found_fraction,
    )
