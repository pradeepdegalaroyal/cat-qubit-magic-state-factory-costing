"""Figures: line + band, Pareto scatter, filled-contour phase map. Muted Tableau palette."""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.ticker import NullFormatter  # noqa: E402

TAB = ["#4e79a7", "#f28e2b", "#e15759", "#76b7b2", "#59a14f", "#edc948", "#b07aa1", "#9c755f"]
DPI = 200


def _save(fig, path: Path) -> None:
    for a in fig.axes:
        if a.get_xscale() == "log":
            a.xaxis.set_minor_formatter(NullFormatter())
    fig.tight_layout()
    fig.savefig(path, dpi=DPI)
    plt.close(fig)


def fig_validation(val_filter, val_rep, path: Path) -> None:
    """Exact vs Monte Carlo (mean +- std over seeds) for the filter and the repetition code."""
    fig, ax = plt.subplots(1, 2, figsize=(10, 4))
    styles = {0.0: ("-", "o"), 0.01: ("--", "s")}
    for k, (q, (ls, mk)) in enumerate(styles.items()):
        rows = [r for r in val_filter if r["q"] == q]
        p = np.array([r["p"] for r in rows])
        ex = np.array([r["exact_flip"] for r in rows])
        mu = np.array([r["mc_flip_mean"] for r in rows])
        sd = np.array([r["mc_flip_std"] for r in rows])
        ax[0].plot(p, ex, ls, color=TAB[k], label=f"exact, readout flip q = {q}")
        ax[0].fill_between(p, np.maximum(mu - sd, 1e-12), mu + sd, color=TAB[k], alpha=0.3)
        ax[0].plot(p, mu, mk, color=TAB[k], ms=5)
    ax[0].plot(p, 35 * p**3, ":", color="gray", label="35 p^3 (leading order)")
    ax[0].set(xscale="log", yscale="log", xlabel="input T-state Z-flip probability p",
              ylabel="output Z-flip probability given accept",
              title="15-to-1 filter: exact enumeration vs sampling")
    ax[0].legend(fontsize=8)
    for k, d in enumerate(sorted({r["d"] for r in val_rep})):
        rows = [r for r in val_rep if r["d"] == d]
        p = np.array([r["p"] for r in rows])
        ex = np.array([r["exact"] for r in rows])
        mu = np.array([r["mc_mean"] for r in rows])
        sd = np.array([r["mc_std"] for r in rows])
        ax[1].plot(p, ex, ["-", "--", "-."][k % 3], color=TAB[k], label=f"d = {d} exact")
        ax[1].fill_between(p, mu - sd, mu + sd, color=TAB[k], alpha=0.3)
        ax[1].plot(p, mu, ["o", "s", "^"][k % 3], color=TAB[k], ms=5)
    ax[1].set(xscale="log", yscale="log", xlabel="physical phase-flip probability per cycle p",
              ylabel="logical phase-flip probability per cycle",
              title="Repetition code majority vote: exact vs sampling")
    ax[1].legend(fontsize=8)
    _save(fig, path)


def fig_pareto(volume, err, levels, front, targets, path: Path) -> None:
    """Scatter of cost vs quality for all designs; Pareto front highlighted."""
    fig, ax = plt.subplots(figsize=(7, 5))
    for k, lv in enumerate(sorted(set(levels))):
        m = levels == lv
        ax.scatter(volume[m], err[m], s=6, alpha=0.35, color=TAB[k],
                   label=f"{lv} distillation level{'s' if lv > 1 else ''}")
    order = np.argsort(volume[front])
    ax.plot(volume[front][order], err[front][order], "-o", color="black", ms=3.5, lw=1.2,
            label="Pareto front")
    for t in targets:
        ax.axhline(t, color="gray", lw=0.6, ls=":")
    ax.set(xscale="log", yscale="log", ylim=(1e-24, 1.0),
           xlabel="space-time volume per output state (qubit-cycles)",
           ylabel="output T-state error probability",
           title="Cost versus quality of all factory designs (g = 1e-4)")
    ax.legend(fontsize=8, loc="upper right")
    _save(fig, path)


def fig_phase(gs, targets, ratio, phys_used, blind_fail, path: Path) -> None:
    """Filled contour of the volume ratio fixed-cat-size / co-optimised over (g, target)."""
    fig, ax = plt.subplots(figsize=(7.5, 5))
    z = np.log10(np.where(np.isfinite(ratio), ratio, np.nan))
    X, Y = np.meshgrid(np.log10(gs), np.log10(targets))
    levels = np.linspace(0, max(0.5, np.nanmax(z)), 11)
    cs = ax.contourf(X, Y, z, levels=levels, cmap="YlGnBu", extend="max")
    fig.colorbar(cs, ax=ax, label="log10 (volume of best fixed cat size / volume of co-optimised design)")
    ax.contourf(X, Y, np.isnan(z).astype(float), levels=[0.5, 1.5], colors="none", hatches=["///"])
    ax.contour(X, Y, blind_fail.astype(float), levels=[0.5], colors=TAB[2], linestyles="--")
    ax.plot(X[phys_used], Y[phys_used], "k^", ms=5, label="physical-level first stage is optimal")
    ax.plot([], [], color=TAB[2], ls="--", label="boundary: bias-blind design misses target")
    ax.plot([], [], color="none", label="hatched: no fixed cat size reaches target")
    ax.plot([], [], color="none", label="white: no design in the grid reaches target")
    ax.set(xlabel="log10 phase-flip probability per cycle per photon, g",
           ylabel="log10 target output error",
           title="Where co-optimising the cat size pays off (fixed sizes tried: 8, 12, 16, 20)")
    ax.legend(fontsize=7, loc="lower left")
    _save(fig, path)


def fig_envelope(targets, series, nbar_star, d_last, path: Path) -> None:
    """Volume vs target (mean +- std over assumption seeds) and optimal cat size / distance."""
    fig, ax = plt.subplots(1, 2, figsize=(10.5, 4.2))
    marks = ["o", "s", "^", "D", "v"]
    styles = ["-", "--", "-.", ":", "-"]
    for k, (name, mu, sd) in enumerate(series):
        ok = np.isfinite(mu)
        if not ok.any():
            continue
        t, m, s = np.array(targets)[ok], mu[ok], sd[ok]
        ax[0].plot(t, m, styles[k % 5], marker=marks[k % 5], ms=4, color=TAB[k], label=name)
        ax[0].fill_between(t, m / 10**s, m * 10**s, color=TAB[k], alpha=0.25)
    ax[0].set(xscale="log", yscale="log", xlabel="target output error",
              ylabel="space-time volume per output (qubit-cycles)\n(geometric mean, band = 1 std of log10)",
              title="Cheapest feasible factory (5 assumption seeds)")
    ax[0].invert_xaxis()
    ax[0].legend(fontsize=8)
    t = np.array(targets)
    for k, (name, (mu, sd), mk, ls) in enumerate(
            [("optimal cat size", nbar_star, "o", "-"), ("last-level distance", d_last, "s", "--")]):
        ok = np.isfinite(mu)
        ax[1].plot(t[ok], mu[ok], ls, marker=mk, ms=4, color=TAB[k], label=name)
        ax[1].fill_between(t[ok], (mu - sd)[ok], (mu + sd)[ok], color=TAB[k], alpha=0.25)
    ax[1].set(xscale="log", xlabel="target output error", ylabel="mean photon number or code distance",
              title="Co-optimised design choices")
    ax[1].invert_xaxis()
    ax[1].legend(fontsize=8)
    _save(fig, path)
