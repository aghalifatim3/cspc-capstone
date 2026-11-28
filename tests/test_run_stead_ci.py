import numpy as np

from cspc.run_stead_ci import bootstrap_ci


def test_constant_values_give_degenerate_ci():
    assert bootstrap_ci(np.ones(30)) == (1.0, 1.0, 1.0)


def test_ci_brackets_estimate_and_is_reproducible():
    v = np.r_[np.ones(30), np.zeros(70)]
    est, lo, hi = bootstrap_ci(v)
    assert est == 0.3
    assert lo < est < hi
    assert bootstrap_ci(v) == (est, lo, hi)
