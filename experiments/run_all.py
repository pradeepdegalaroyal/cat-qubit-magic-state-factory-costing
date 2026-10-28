"""Reproduce every result and figure.  Usage: python experiments/run_all.py [--quick]"""
from __future__ import annotations

import argparse
import csv
import json
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from catfactory import (Params, best_design, enumerate_designs, filter_joint, mc_filter,  # noqa: E402
                        mc_p_maj, p_maj, pareto_mask, evaluate_designs)
from catfactory.plotting import fig_envelope, fig_pareto, fig_phase, fig_validation  # noqa: E402
from catfactory.search import levels_of, precompute  # noqa: E402

SEEDS = [0, 1, 2, 3, 4]
TARGETS = [1e-4, 1e-6, 1e-9, 1e-12, 1e-15]
FIXED_NBARS = [8.0, 12.0, 16.0, 20.0]


def write_csv(path: Path, rows: list[dict]) -> None:
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def row_for(method, target, gi, m, D, N):
    if gi is None:
        return dict(method=method, target=target, feasible=0, nbar="", dists="", err="",
                    err_over_target="", volume="", footprint="")
    ok = int(m["err"] <= target)
    return dict(method=method, target=target, feasible=ok, nbar=float(N[gi]),
                dists="-".join(str(x) for x in D[gi] if x > 0), err=m["err"],
                err_over_target=m["err"] / target, volume=m["volume"], footprint=m["footprint"])


def validation(n_mc: int):
    vf, vr = [], []
    for q in (0.0, 0.01):
        for p in np.logspace(np.log10(0.02), np.log10(0.2), 6):
            ok, bad = filter_joint(p, q)
            res = [mc_filter(p, q, n_mc, np.random.default_rng(s)) for s in SEEDS]
            flips = np.array([r[1] for r in res])
            vf.append(dict(q=q, p=float(p), exact_accept=float(ok + bad), exact_flip=float(bad / (ok + bad)),
                           mc_accept_mean=float(np.mean([r[0] for r in res])),
                           mc_flip_mean=float(flips.mean()), mc_flip_std=float(flips.std(ddof=1))))
    for d in (3, 5, 7):
        for p in np.logspace(np.log10(0.03), np.log10(0.3), 6):
            res = [mc_p_maj(d, p, n_mc * 2, np.random.default_rng(100 + s)) for s in SEEDS]
            vr.append(dict(d=d, p=float(p), exact=float(p_maj(d, p)), mc_mean=float(np.mean(res)),
                           mc_std=float(np.std(res, ddof=1))))
    return vf, vr


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true", help="smoke run, under one minute")
    args = ap.parse_args()
    quick = args.quick
    res_dir, fig_dir = ROOT / "results", ROOT / "figures"
    if quick:
        res_dir, fig_dir = ROOT / "results_quick", ROOT / "figures_quick"
    res_dir.mkdir(exist_ok=True)
    fig_dir.mkdir(exist_ok=True)
    t0 = time.time()
    P = Params()
    D, N = enumerate_designs()
    pre = precompute(D, N, P)
    summary: dict = {"n_designs": int(len(N)), "quick": quick}

    # ---- E1 validation -----------------------------------------------------------------
    vf, vr = validation(20_000 if quick else 500_000)
    write_csv(res_dir / "validation_filter.csv", vf)
    write_csv(res_dir / "validation_repcode.csv", vr)
    fig_validation(vf, vr, fig_dir / "fig1_validation.png")
    z = [(r["mc_flip_mean"] - r["exact_flip"]) / max(r["mc_flip_std"] / np.sqrt(len(SEEDS)), 1e-15)
         for r in vf if r["p"] > 0.05]
    summary["filter_max_abs_z"] = float(np.max(np.abs(z)))
    ok, bad = filter_joint(1e-3, 0.0)
    summary["leading_coefficient_35"] = float(bad / (ok + bad) / 1e-9)
    print(f"[E1] validation done ({time.time() - t0:.0f}s)")

    # ---- E2 main comparison over targets --------------------------------------------------
    rows = []
    methods = {
        "co-optimised (n, d1..d3)": dict(),
        "co-optimised, up to 2 levels": dict(max_levels=2),
        "co-optimised, single level": dict(max_levels=1),
    }
    for nb in FIXED_NBARS:
        methods[f"fixed cat size {nb:.0f}, bias-aware"] = dict(fixed_nbar=nb)
    methods["bias-blind, cat size 4 (Z-only optimum)"] = dict(include_x=False, fixed_nbar=4.0)
    methods["bias-blind, cat size 8"] = dict(include_x=False, fixed_nbar=8.0)
    methods["bias-blind, cat size 12"] = dict(include_x=False, fixed_nbar=12.0)
    keep_phys = D[:, 0] >= 3
    for tgt in TARGETS:
        for name, kw in methods.items():
            gi, m, _ = best_design(D, N, P, tgt, pre=pre, **kw)
            rows.append(row_for(name, tgt, gi, m, D, N))
        gi, m, _ = best_design(D, N, P, tgt, pre=pre, allowed=keep_phys)
        rows.append(row_for("co-optimised, no physical-level stage", tgt, gi, m, D, N))
        # random search with a fixed evaluation budget (classical baseline), 5 seeds
        for s in SEEDS:
            gi, m, _ = best_design(D, N, P, tgt, rng=np.random.default_rng(s), budget=300, pre=pre)
            r = row_for("random search (300 evals)", tgt, gi, m, D, N)
            r["seed"] = s
            rows.append(r)
    for r in rows:
        r.setdefault("seed", "")
    write_csv(res_dir / "main_comparison.csv", rows)
    print(f"[E2] main comparison done ({time.time() - t0:.0f}s)")

    # ---- E3 Pareto front --------------------------------------------------------------------
    m_all = evaluate_designs(D, N, P)
    front = pareto_mask(m_all["volume"], m_all["err"])
    lv = levels_of(D)
    fig_pareto(m_all["volume"], m_all["err"], lv, front, TARGETS, fig_dir / "fig2_pareto.png")
    write_csv(res_dir / "pareto_front.csv", [
        dict(nbar=float(N[i]), dists="-".join(str(x) for x in D[i] if x > 0), err=float(m_all["err"][i]),
             volume=float(m_all["volume"][i]), footprint=float(m_all["footprint"][i]))
        for i in np.flatnonzero(front)])
    summary["pareto_size"] = int(front.sum())
    print(f"[E3] pareto done ({time.time() - t0:.0f}s)")

    # ---- E4 phase map over (g, target) -----------------------------------------------------
    n_g, n_t = (5, 5) if quick else (14, 14)
    gs = np.logspace(-5, np.log10(4e-4), n_g)
    tg = np.logspace(-4, -15, n_t)
    ratio = np.full((n_t, n_g), np.nan)
    phys = np.zeros((n_t, n_g), dtype=bool)
    blind_fail = np.zeros((n_t, n_g), dtype=bool)
    prow = []
    for j, g in enumerate(gs):
        Pg = Params(g=float(g))
        preg = precompute(D, N, Pg)
        for i, t in enumerate(tg):
            a, ma, _ = best_design(D, N, Pg, float(t), pre=preg)
            b, mb, _ = best_design(D, N, Pg, float(t), pre=preg, allowed=np.isin(N, FIXED_NBARS))
            c, mc_, _ = best_design(D, N, Pg, float(t), include_x=False, fixed_nbar=8.0, pre=preg)
            e, me, _ = best_design(D, N, Pg, float(t), pre=preg, allowed=keep_phys)
            if a is not None and b is not None:
                ratio[i, j] = mb["volume"] / ma["volume"]
            if a is not None:
                phys[i, j] = D[a, 0] == 1 and levels_of(D[a:a + 1])[0] > 1
            blind_fail[i, j] = (c is not None) and (mc_["err"] > t)
            prow.append(dict(g=float(g), target=float(t), coopt_volume=ma["volume"] if a is not None else "",
                             coopt_nbar=float(N[a]) if a is not None else "",
                             coopt_dists="-".join(str(x) for x in D[a] if x > 0) if a is not None else "",
                             fixed_best_volume=mb["volume"] if b is not None else "",
                             nophys_volume=me["volume"] if e is not None else "",
                             blind8_err_over_target=mc_["err"] / t if c is not None else ""))
    write_csv(res_dir / "phase_map.csv", prow)
    fig_phase(gs, tg, ratio, phys, blind_fail, fig_dir / "fig3_phase.png")
    summary["phase_cells"] = int(ratio.size)
    summary["phase_cells_coopt_feasible"] = int(sum(1 for r in prow if r["coopt_volume"] != ""))
    summary["phase_cells_fixed_infeasible_but_coopt_feasible"] = int(
        sum(1 for r in prow if r["coopt_volume"] != "" and r["fixed_best_volume"] == ""))
    fin = ratio[np.isfinite(ratio)]
    summary["phase_ratio_median"] = float(np.median(fin)) if fin.size else None
    summary["phase_ratio_max"] = float(np.max(fin)) if fin.size else None
    summary["phase_cells_physical_stage_optimal"] = int(phys.sum())
    gain = [float(r["nophys_volume"]) / float(r["coopt_volume"]) for r in prow
            if r["coopt_volume"] != "" and r["nophys_volume"] != ""]
    summary["nophys_over_coopt_median"] = float(np.median(gain))
    summary["nophys_over_coopt_max"] = float(np.max(gain))
    summary["phase_cells_nophys_infeasible_but_coopt_feasible"] = int(
        sum(1 for r in prow if r["coopt_volume"] != "" and r["nophys_volume"] == ""))
    summary["phase_cells_blind8_misses_target"] = int(blind_fail.sum())
    print(f"[E4] phase map done ({time.time() - t0:.0f}s)")

    # ---- E5 robustness over assumption seeds + bit-flip floor sweep ------------------------
    rob = []
    vol = {k: np.full((len(SEEDS), len(TARGETS)), np.nan) for k in ["co", "f12", "f16", "f20"]}
    nstar = np.full((len(SEEDS), len(TARGETS)), np.nan)
    dlast = np.full((len(SEEDS), len(TARGETS)), np.nan)
    for si, s in enumerate(SEEDS):
        Ps = P.jitter(s)
        pres = precompute(D, N, Ps)
        for ti, t in enumerate(TARGETS):
            for key, kw in [("co", {}), ("f12", dict(fixed_nbar=12.0)), ("f16", dict(fixed_nbar=16.0)),
                            ("f20", dict(fixed_nbar=20.0))]:
                gi, m, _ = best_design(D, N, Ps, t, pre=pres, **kw)
                if gi is not None:
                    vol[key][si, ti] = m["volume"]
                    if key == "co":
                        nstar[si, ti] = N[gi]
                        dlast[si, ti] = D[gi][D[gi] > 0][-1]
                rob.append(dict(seed=s, target=t, method=key, volume=m["volume"] if gi is not None else "",
                                nbar=float(N[gi]) if gi is not None else ""))
    write_csv(res_dir / "robustness_seeds.csv", rob)

    def ms(a):
        with np.errstate(all="ignore"):
            allok = np.all(np.isfinite(a), axis=0)
            return np.where(allok, a.mean(axis=0), np.nan), np.where(allok, a.std(axis=0, ddof=1), np.nan)

    series = [("co-optimised cat size and distances", *ms(vol["co"])),
              ("fixed cat size 12", *ms(vol["f12"])),
              ("fixed cat size 16", *ms(vol["f16"])),
              ("fixed cat size 20", *ms(vol["f20"]))]

    def geo(a):  # geometric mean and multiplicative spread, for a log-axis band
        mu, sd = ms(np.log10(a))
        return 10**mu, sd

    gseries = [(n, *geo(vol[k])) for n, k in zip([x[0] for x in series], ["co", "f12", "f16", "f20"])]
    fig_envelope(TARGETS, gseries, ms(nstar), ms(dlast), fig_dir / "fig4_envelope.png")
    summary["robust_volume_mean"] = {n: [None if not np.isfinite(x) else float(x) for x in mu]
                                     for n, mu, _ in series}
    summary["robust_volume_std"] = {n: [None if not np.isfinite(x) else float(x) for x in sd]
                                    for n, _, sd in series}
    summary["robust_nbar_star_mean"] = [None if not np.isfinite(x) else float(x) for x in ms(nstar)[0]]
    summary["robust_nbar_star_std"] = [None if not np.isfinite(x) else float(x) for x in ms(nstar)[1]]

    sweep = []
    for scale in (1e-4, 1e-2, 1.0, 1e2, 1e4):
        Pe = Params(eps0=scale)
        pree = precompute(D, N, Pe)
        for t in (1e-6, 1e-9, 1e-12):
            gi, m, _ = best_design(D, N, Pe, t, pre=pree)
            sweep.append(dict(eps0=scale, target=t, nbar=float(N[gi]) if gi is not None else "",
                              dists="-".join(str(x) for x in D[gi] if x > 0) if gi is not None else "",
                              volume=m["volume"] if gi is not None else ""))
    write_csv(res_dir / "bitflip_prefactor_sweep.csv", sweep)
    print(f"[E5] robustness done ({time.time() - t0:.0f}s)")

    summary["runtime_s"] = round(time.time() - t0, 1)
    with open(res_dir / "summary.json", "w") as f:
        json.dump(summary, f, indent=2)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
