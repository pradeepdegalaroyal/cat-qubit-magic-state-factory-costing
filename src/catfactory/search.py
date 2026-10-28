"""Design-space enumeration, exhaustive/random search, Pareto front."""
from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations_with_replacement

import numpy as np

from .factory import evaluate_designs
from .params import Params

DISTANCES = tuple(range(1, 26, 2))
NBARS = tuple(range(4, 33, 2))


@dataclass(frozen=True)
class Design:
    """A factory design: cat size and per-level code distances."""

    nbar: float
    dists: tuple[int, ...]

    @property
    def levels(self) -> int:
        return len(self.dists)


def enumerate_designs(max_levels: int = 3, nbars=NBARS, distances=DISTANCES):
    """All designs with non-decreasing distances; levels above the first need ``d >= 3``."""
    rows, nb = [], []
    for lv in range(1, max_levels + 1):
        for combo in combinations_with_replacement(distances, lv):
            if lv > 1 and combo[-1] < 3:
                continue
            for n in nbars:
                rows.append(list(combo) + [-1] * (max_levels - lv))
                nb.append(n)
    return np.array(rows, dtype=int), np.array(nb, dtype=float)


def levels_of(dists: np.ndarray) -> np.ndarray:
    """Number of distillation levels of each design."""
    return (dists > 0).sum(axis=1)


def precompute(dists, nbar, P: Params) -> dict:
    """Metrics of every design under the bias-aware (True) and Z-only (False) models."""
    return {True: evaluate_designs(dists, nbar, P, True), False: evaluate_designs(dists, nbar, P, False)}


def best_design(dists, nbar, P: Params, target: float, *, include_x: bool = True,
                eval_x: bool = True, max_levels: int = 3, fixed_nbar: float | None = None,
                rng: np.random.Generator | None = None, budget: int | None = None,
                pre: dict | None = None, allowed: np.ndarray | None = None):
    """Cheapest design whose error is <= ``target`` under the model the designer uses.

    ``include_x`` is the model the designer optimises with; ``eval_x`` is the true model the
    chosen design is then scored with. ``include_x=False, eval_x=True`` is the bias-blind recipe.
    ``pre`` is an optional :func:`precompute` cache; ``allowed`` an optional boolean design mask.
    Returns ``(index, metrics_true, metrics_designer)`` or ``(None, None, None)`` if infeasible.
    """
    if pre is None:
        pre = precompute(dists, nbar, P)
    mask = levels_of(dists) <= max_levels
    if fixed_nbar is not None:
        mask &= nbar == fixed_nbar
    if allowed is not None:
        mask &= allowed
    idx = np.flatnonzero(mask)
    if budget is not None and rng is not None:
        idx = rng.choice(idx, size=min(budget, idx.size), replace=False)
    feas = pre[include_x]["err"][idx] <= target
    if not feas.any():
        return None, None, None
    cand = idx[feas]
    gi = int(cand[np.argmin(pre[include_x]["volume"][cand])])
    return (gi, {k: float(v[gi]) for k, v in pre[eval_x].items()},
            {k: float(v[gi]) for k, v in pre[include_x].items()})


def pareto_mask(volume: np.ndarray, err: np.ndarray) -> np.ndarray:
    """Boolean mask of designs not dominated in (volume, error), both minimised."""
    order = np.lexsort((err, volume))
    keep = np.zeros(volume.size, dtype=bool)
    best = np.inf
    for i in order:
        if err[i] < best:
            keep[i] = True
            best = err[i]
    return keep
