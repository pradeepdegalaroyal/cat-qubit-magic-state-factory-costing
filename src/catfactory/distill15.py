"""15-to-1 distillation filter on Z-type faults: exact enumeration and Monte Carlo sampling.

The 15 raw T states carry independent Z flips (probability ``p``). Four parity checks (the
syndrome is the XOR of the 1-based positions of flipped qubits) are measured; each readout
flips with probability ``q``. The round is accepted when the *observed* syndrome is 0. The
output is wrong when the parity of the Z-flip pattern is odd (Z on all 15 qubits is the
logical operator), which for undetected patterns first happens at weight 3 (35 patterns).
"""
from __future__ import annotations

from functools import lru_cache

import numpy as np

N_IN = 15
N_CHECKS = 4


@lru_cache(maxsize=1)
def syndrome_table() -> np.ndarray:
    """Counts ``N[s, parity, w]`` of Z patterns with syndrome ``s``, parity and weight ``w``."""
    e = np.arange(2**N_IN, dtype=np.int64)
    syn = np.zeros_like(e)
    wt = np.zeros_like(e)
    for j in range(N_IN):
        bit = (e >> j) & 1
        syn ^= bit * (j + 1)
        wt += bit
    table = np.zeros((16, 2, N_IN + 1), dtype=np.int64)
    np.add.at(table, (syn, wt & 1, wt), 1)
    return table


def filter_joint(p, q):
    """Exact joint probabilities ``(P[accept, output ok], P[accept, output flipped])``."""
    p = np.asarray(p, dtype=float)[..., None, None, None]
    q = np.asarray(q, dtype=float)[..., None, None, None]
    tab = syndrome_table()
    w = np.arange(N_IN + 1)
    sw = np.array([bin(x).count("1") for x in range(16)])[:, None, None]
    pw = p**w * (1.0 - p) ** (N_IN - w)                       # (..., 1, 1, 16)
    qs = (q**sw) * ((1.0 - q) ** (N_CHECKS - sw))             # (..., 16, 1, 1)
    joint = (tab * pw * qs).sum(axis=(-3, -1))                # (..., 2)
    return joint[..., 0], joint[..., 1]


def mc_filter(p: float, q: float, n: int, rng: np.random.Generator) -> tuple[float, float]:
    """Monte Carlo ``(P_accept, P_flip | accept)`` for the same model as :func:`filter_joint`."""
    e = rng.random((n, N_IN)) < p
    syn = np.zeros(n, dtype=np.int64)
    for j in range(N_IN):
        syn ^= e[:, j].astype(np.int64) * (j + 1)
    m = rng.random((n, N_CHECKS)) < q
    obs = syn ^ (m.astype(np.int64) * (1 << np.arange(N_CHECKS))).sum(axis=1)
    acc = obs == 0
    par = e.sum(axis=1) & 1
    n_acc = int(acc.sum())
    return n_acc / n, (float(par[acc].sum()) / n_acc if n_acc else float("nan"))
