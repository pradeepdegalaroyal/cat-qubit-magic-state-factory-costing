"""One 15-to-1 level and a multi-level factory design, evaluated on arrays of designs."""
from __future__ import annotations

import numpy as np

from .distill15 import filter_joint
from .params import Params
from .repcode import p_maj


def combine(a, b):
    """Probability that exactly one of two independent flips happens."""
    return a + b - 2.0 * a * b


def level(pz_in, px_in, d, nbar, P: Params, include_x: bool = True):
    """Evaluate one distillation level at code distance ``d`` and cat size ``nbar``.

    Returns ``(pz_out, px_out, p_accept, volume)`` where ``volume`` is qubit-cycles per attempt.
    Z flips are filtered by the 15-to-1 checks; X flips (bit flips) are not, and are propagated
    additively (a conservative assumption, see docs/METHOD.md).
    """
    d = np.asarray(d, dtype=int)
    nbar = np.asarray(nbar, dtype=float)
    p0, eps = P.p0(nbar), P.eps(nbar)
    cycles = P.c_t * d
    qz = np.minimum(0.5, cycles * p_maj(d, p0))
    qx = 1.0 - (1.0 - eps) ** (d * cycles) if include_x else np.zeros_like(qz)
    p_eff = combine(np.asarray(pz_in, dtype=float), qz)
    ok, bad = filter_joint(p_eff, qz)
    p_acc = ok + bad
    pz_out = combine(bad / p_acc, P.out_exposure * qz)
    px_out = 1.0 - (1.0 - np.asarray(px_in, dtype=float)) ** 15 * (1.0 - qx) ** P.tiles
    volume = P.tiles * (2.0 * d - 1.0) * cycles
    return pz_out, px_out, p_acc, volume


def evaluate_designs(dists: np.ndarray, nbar: np.ndarray, P: Params, include_x: bool = True):
    """Evaluate factories given distances per level (``-1`` pads unused levels).

    ``dists`` has shape ``(N, L)`` (level 1 first), ``nbar`` shape ``(N,)``. Returns a dict of
    arrays: ``err`` (total output error), ``pz``, ``px``, ``volume`` (qubit-cycles per accepted
    output state, including the cost of all inputs) and ``footprint`` (qubits).
    """
    n, n_lv = dists.shape
    nbar = np.asarray(nbar, dtype=float)
    pz = P.c_inj * P.p0(nbar) * np.ones(n)
    px = (2.0 * P.eps(nbar) if include_x else 0.0) * np.ones(n)
    cost = np.zeros(n)
    foot = np.zeros(n)
    for lv in range(n_lv):
        active = dists[:, lv] > 0
        if not active.any():
            continue
        d = np.where(active, dists[:, lv], 3)
        pz_n, px_n, p_acc, vol = level(pz, px, d, nbar, P, include_x)
        cost_n = (vol + 15.0 * cost) / p_acc
        pz = np.where(active, pz_n, pz)
        px = np.where(active, px_n, px)
        cost = np.where(active, cost_n, cost)
        foot = np.where(active, np.maximum(foot, P.tiles * (2.0 * d - 1.0)), foot)
    return {"err": combine(pz, px), "pz": pz, "px": px, "volume": cost, "footprint": foot}
