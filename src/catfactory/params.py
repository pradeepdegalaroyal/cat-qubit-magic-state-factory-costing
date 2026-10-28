"""Assumed hardware and layout parameters (illustrative, not calibrated to a device)."""
from __future__ import annotations

from dataclasses import dataclass, replace

import numpy as np


@dataclass(frozen=True)
class Params:
    """Parametric cat-qubit repetition-code model.

    Per code cycle, a cat qubit with mean photon number ``nbar`` suffers a phase flip with
    probability ``g * nbar + p_floor`` and a bit flip with probability ``eps0 * exp(-2 nbar)``.
    """

    g: float = 1e-4            # phase-flip probability per cycle per photon (photon-loss term)
    p_floor: float = 1e-4      # photon-number independent phase-flip probability per cycle
    eps0: float = 1.0          # prefactor of the exponentially suppressed bit-flip probability
    c_t: float = 6.0           # factory round length in units of d code cycles
    tiles: int = 11            # logical patches that live for one 15-to-1 round
    c_inj: float = 10.0        # raw T-state injection error in units of the phase-flip probability
    out_exposure: float = 0.5  # fraction of a round the unfiltered output patch is exposed to
    nbar0: float = 8.0         # default cat size of a designer who does not co-optimise it

    def p0(self, nbar):
        """Physical phase-flip probability per cycle."""
        return self.g * np.asarray(nbar, dtype=float) + self.p_floor

    def eps(self, nbar):
        """Physical bit-flip probability per cycle."""
        return self.eps0 * np.exp(-2.0 * np.asarray(nbar, dtype=float))

    def jitter(self, seed: int, sigma: float = 0.25) -> "Params":
        """Log-normal perturbation of the assumptions (used for the robustness seeds)."""
        rng = np.random.default_rng(seed)
        f = np.exp(rng.normal(0.0, sigma, size=6))
        return replace(
            self,
            g=self.g * f[0],
            p_floor=self.p_floor * f[1],
            eps0=self.eps0 * f[2],
            c_t=self.c_t * f[3],
            tiles=max(5, int(round(self.tiles * f[4]))),
            c_inj=self.c_inj * f[5],
        )
