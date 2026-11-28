import numpy as np
import pandas as pd

from cspc.run_stead_test import run_tests, snr_hit_table


def _errors(p_hit_low, p_hit_high, n=300, seed=0):
    rng = np.random.default_rng(seed)
    snr = np.linspace(5, 70, n)
    p = np.where(snr < 40, p_hit_low, p_hit_high)
    hit = rng.random(n) < p
    err = np.where(hit, 0.1, 3.0)
    err[:5] = np.nan  # a few missed detections
    return pd.DataFrame({"snr_db": snr, "error_s": err})


def test_table_counts_add_up():
    t = snr_hit_table(_errors(0.5, 0.9))
    assert t.shape == (3, 2)
    assert t.sum() == 300


def test_strong_dependence_is_significant():
    res = run_tests(snr_hit_table(_errors(0.3, 0.95)))
    assert res["p_chi2"] < 0.001
    assert res["p_fisher_low_vs_high"] < 0.001
    assert res["odds_ratio_high_vs_low"] > 1


def test_no_dependence_is_not_significant():
    res = run_tests(snr_hit_table(_errors(0.7, 0.7)))
    assert res["p_chi2"] > 0.01
