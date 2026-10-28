"""Fast tests for the factory model."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from catfactory import (Params, best_design, enumerate_designs, evaluate_designs,  # noqa: E402
                        filter_joint, mc_filter, p_maj, pareto_mask, syndrome_table)


def test_syndrome_table_counts():
    tab = syndrome_table()
    assert tab.sum() == 2**15
    assert tab[0, 1, 3] == 35          # undetected, odd-parity, weight 3
    assert tab[0, 1, 1] == 0 and tab[0, 1, 2] == 0  # distance three


def test_filter_leading_order_is_35_p_cubed():
    ok, bad = filter_joint(1e-3, 0.0)
    assert abs(bad / (ok + bad) / 1e-9 - 35.0) < 0.5


def test_filter_matches_sampling():
    p, q = 0.1, 0.01
    ok, bad = filter_joint(p, q)
    acc, flip = mc_filter(p, q, 300_000, np.random.default_rng(1))
    assert abs(acc - (ok + bad)) < 0.01
    assert abs(flip - bad / (ok + bad)) < 0.01


def test_p_maj_values():
    assert abs(p_maj(3, 0.1) - (3 * 0.01 * 0.9 + 0.001)) < 1e-12
    assert p_maj(1, 0.2) == 0.2
    assert p_maj(7, 0.01) < p_maj(5, 0.01) < p_maj(3, 0.01)


def test_bitflips_create_error_floor():
    P = Params()
    d = np.array([[7, -1, -1]])
    low = evaluate_designs(d, np.array([4.0]), P)["err"][0]
    high = evaluate_designs(d, np.array([14.0]), P)["err"][0]
    blind = evaluate_designs(d, np.array([4.0]), P, include_x=False)["err"][0]
    assert low > 100 * high and blind < low


def test_search_feasible_and_blind_gap():
    D, N = enumerate_designs(max_levels=2, nbars=(4, 8, 12, 16), distances=(1, 3, 5, 7, 9))
    P = Params()
    gi, m, _ = best_design(D, N, P, 1e-6)
    assert gi is not None and m["err"] <= 1e-6
    gi, m, md = best_design(D, N, P, 1e-4, include_x=False, fixed_nbar=4.0)
    assert md["err"] <= 1e-4 < m["err"]      # Z-only recipe misses the target in truth


def test_pareto_mask():
    v = np.array([1.0, 2.0, 3.0, 2.5])
    e = np.array([0.5, 0.2, 0.1, 0.3])
    assert pareto_mask(v, e).tolist() == [True, True, True, False]
