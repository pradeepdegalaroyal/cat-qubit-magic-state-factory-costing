"""Phase-flip repetition code on d cat qubits: logical phase-flip error per cycle."""
from __future__ import annotations

import numpy as np
from scipy.special import comb


def p_maj(d, p) -> np.ndarray:
    """Probability that a majority of ``d`` (odd) independent qubits flip, each with prob ``p``.

    Exact binomial tail; broadcasts over ``d`` and ``p``.
    """
    d_arr, p_arr = np.broadcast_arrays(np.asarray(d, dtype=int), np.asarray(p, dtype=float))
    out = np.zeros(d_arr.shape)
    for k in range(1, int(d_arr.max()) + 1):
        mask = (2 * k > d_arr) & (k <= d_arr)
        if not mask.any():
            continue
        dk, pk = d_arr[mask], p_arr[mask]
        out[mask] += comb(dk, k) * pk**k * (1.0 - pk) ** (dk - k)
    return out


def mc_p_maj(d: int, p: float, n: int, rng: np.random.Generator) -> float:
    """Monte Carlo estimate of :func:`p_maj` (majority vote over ``d`` sampled bits)."""
    flips = rng.random((n, d)) < p
    return float(np.mean(flips.sum(axis=1) * 2 > d))
