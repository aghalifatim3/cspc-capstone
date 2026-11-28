"""Hypothesis tests: does the STA/LTA hit rate depend on the signal-to-noise ratio?"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency, fisher_exact

LABELS = ["low", "mid", "high"]


def snr_hit_table(errors, tol_s=1.0):
    """3x2 table (hit, miss) per SNR tercile; a missed detection counts as a miss."""
    e = errors["error_s"].to_numpy(dtype=float)
    hit = ~np.isnan(e) & (np.abs(e) <= tol_s)
    tercile = pd.qcut(errors["snr_db"].rank(method="first"), 3, labels=LABELS)
    rows = []
    for lab in LABELS:
        m = (tercile == lab).to_numpy()
        rows.append([int(hit[m].sum()), int((~hit[m]).sum())])
    return np.array(rows)


def run_tests(table):
    """Chi-square over all terciles and Fisher exact test, low versus high."""
    chi2, p_chi, dof, _ = chi2_contingency(table)
    odds, p_fisher = fisher_exact([table[2], table[0]])
    return {
        "chi2": float(chi2), "dof": int(dof), "p_chi2": float(p_chi),
        "odds_ratio_high_vs_low": float(odds), "p_fisher_low_vs_high": float(p_fisher),
    }


def main(errors_csv, out_csv):
    errors = pd.read_csv(errors_csv)
    table = snr_hit_table(errors)
    res = run_tests(table)
    for lab, (h, m) in zip(LABELS, table):
        res[f"hits_{lab}"], res[f"misses_{lab}"] = int(h), int(m)
    out = pd.DataFrame([res])
    Path(out_csv).parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(out_csv, index=False)
    print(out.T.to_string(header=False))
    return out


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
