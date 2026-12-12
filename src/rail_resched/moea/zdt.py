"""ZDT1, ZDT2 and ZDT3 test problems (Zitzler, Deb and Thiele 2000) on ``[0, 1]^d``."""

from dataclasses import dataclass
from typing import Literal

import numpy as np
from numpy.typing import NDArray

from rail_resched.moea.protocols import Evaluation

ZdtName = Literal["zdt1", "zdt2", "zdt3"]
G_SCALE = 9.0
ZDT3_FREQUENCY = 10.0 * np.pi


@dataclass(frozen=True)
class Zdt:
    """One ZDT problem with ``dimensions`` variables."""

    name: ZdtName
    dimensions: int = 30

    @property
    def lower(self) -> NDArray[np.float64]:
        """Lower bounds, all zero."""
        return np.zeros(self.dimensions)

    @property
    def upper(self) -> NDArray[np.float64]:
        """Upper bounds, all one."""
        return np.ones(self.dimensions)

    def evaluate(self, genomes: NDArray[np.generic]) -> Evaluation:
        """Objectives ``(f1, f2)``, shape ``(P, 2)``; every point is feasible."""
        x = np.asarray(genomes, dtype=np.float64)
        f1 = x[:, 0]
        g = 1.0 + G_SCALE * x[:, 1:].sum(axis=1) / (self.dimensions - 1)
        ratio = f1 / g
        if self.name == "zdt1":
            h = 1.0 - np.sqrt(ratio)
        elif self.name == "zdt2":
            h = 1.0 - ratio**2
        else:
            h = 1.0 - np.sqrt(ratio) - ratio * np.sin(ZDT3_FREQUENCY * f1)
        return Evaluation(np.column_stack([f1, g * h]), np.zeros(len(x)))
