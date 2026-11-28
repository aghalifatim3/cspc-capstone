"""Bootstrap 95% confidence intervals for the STEAD test-half results."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from cspc.io import load_stead
from cspc.metrics import pick_errors
from cspc.run_stead import EQ, FS, split
from cspc.stalta import detect_onset, sta_lta


def bootstrap_ci(values, n_boot=5000, seed=0, alpha=0.05):
    """Percentile bootstrap CI of the mean. Returns (estimate, low, high)."""
    v = np.asarray(values, dtype=float)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(v), size=(n_boot, len(v)))
    means = v[idx].mean(axis=1)
    return (float(v.mean()),
            float(np.quantile(means, alpha / 2)),
            float(np.quantile(means, 1 - alpha / 2)))


def main(sample_dir, metrics_csv, out_csv):
    best = pd.read_csv(metrics_csv).iloc[0]
    n_sta, n_lta, thr = int(best["n_sta"]), int(best["n_lta"]), float(best["threshold"])

    meta, signals = load_stead(sample_dir)
    _, test = split(meta)
    eq = test[test["trace_category"] == EQ]
    noise = test[test["trace_category"] == "noise"]

    def pred(names):
        return [detect_onset(sta_lta(signals[n], n_sta, n_lta), thr) for n in names]

    err = pick_errors(pred(eq["trace_name"]), eq["p_arrival_sample"].to_numpy(), FS)
    detected = ~np.isnan(err)
    hit = detected & (np.abs(err) <= 1.0)
    fired = np.array([p is not None for p in pred(noise["trace_name"])])

    rows = []
    for name, vals in [("detection_rate", detected), ("hit_rate", hit),
                       ("false_alarm_rate", fired)]:
        est, lo, hi = bootstrap_ci(vals)
        rows.append({"metric": name, "estimate": est, "ci_low": lo,
                     "ci_high": hi, "n": len(vals)})
    out = pd.DataFrame(rows)
    Path(out_csv).parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(out_csv, index=False)
    print(out.round(3).to_string(index=False))


if __name__ == "__main__":
    main(*sys.argv[1:4])
