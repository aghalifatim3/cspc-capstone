"""Run STA/LTA on the STEAD sample: tune on one half, report on the other."""
import sys
from itertools import product
from pathlib import Path

import numpy as np
import pandas as pd

from cspc.io import load_stead
from cspc.metrics import false_alarm_rate, pick_errors, summarize
from cspc.stalta import detect_onset, sta_lta

STA = (10, 15, 25, 50, 100)
LTA = (200, 300, 400)
THR = tuple(np.arange(2.0, 10.5, 0.5))
MAX_FAR = 0.05
FS = 100.0
EQ = "earthquake_local"


def mean_snr(s):
    """STEAD stores snr_db as a string like '[56.8 55.4 47.4]'; average the channels."""
    return float(np.nanmean(np.array(str(s).strip("[]").split(), dtype=float)))


def split(meta, seed=0):
    """Stratified 50/50 split into (tune, test) by trace_category."""
    rng = np.random.default_rng(seed)
    tune_idx = []
    for _, g in meta.groupby("trace_category"):
        idx = rng.permutation(g.index.to_numpy())
        tune_idx.extend(idx[: len(idx) // 2])
    mask = meta.index.isin(tune_idx)
    return meta[mask], meta[~mask]


def score(sub, ratios, thr):
    """Metrics for one threshold; also returns earthquake rows and their errors."""
    eq = sub[sub["trace_category"] == EQ]
    noise = sub[sub["trace_category"] == "noise"]
    pred_eq = [detect_onset(ratios[n], thr) for n in eq["trace_name"]]
    pred_noise = [detect_onset(ratios[n], thr) for n in noise["trace_name"]]
    err = pick_errors(pred_eq, eq["p_arrival_sample"].to_numpy(), FS)
    out = summarize(err)
    out["false_alarm_rate"] = false_alarm_rate(pred_noise)
    return out, eq, err


def main(sample_dir, out_dir):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    meta, signals = load_stead(sample_dir)
    tune, test = split(meta)

    rows = []
    for n_sta, n_lta in product(STA, LTA):
        ratios = {n: sta_lta(signals[n], n_sta, n_lta) for n in tune["trace_name"]}
        for thr in THR:
            s, _, _ = score(tune, ratios, thr)
            rows.append({"n_sta": n_sta, "n_lta": n_lta, "threshold": float(thr), **s})
    grid = pd.DataFrame(rows)
    grid.to_csv(out_dir / "stead_grid.csv", index=False)

    ok = grid[grid["false_alarm_rate"] <= MAX_FAR]
    if ok.empty:
        raise SystemExit("no configuration satisfies the false-alarm limit")
    best = ok.sort_values(["hit_rate", "median_abs_err_s"], ascending=[False, True]).iloc[0]
    n_sta, n_lta, thr = int(best["n_sta"]), int(best["n_lta"]), float(best["threshold"])

    ratios = {n: sta_lta(signals[n], n_sta, n_lta) for n in test["trace_name"]}
    overall, eq, err = score(test, ratios, thr)
    rows = [{"group": "all", **overall}]

    snr = eq["snr_db"].map(mean_snr).to_numpy()
    tercile = pd.qcut(pd.Series(snr).rank(method="first"), 3, labels=["low", "mid", "high"])
    for lab in ["low", "mid", "high"]:
        m = (tercile == lab).to_numpy()
        s = summarize(err[m])
        s["false_alarm_rate"] = np.nan
        s["snr_min_db"], s["snr_max_db"] = float(snr[m].min()), float(snr[m].max())
        rows.append({"group": f"snr_{lab}", **s})
    metrics = pd.DataFrame(rows)
    metrics["n_sta"], metrics["n_lta"], metrics["threshold"] = n_sta, n_lta, thr
    metrics.to_csv(out_dir / "stead_metrics.csv", index=False)

    pd.DataFrame({"trace_name": eq["trace_name"].to_numpy(), "snr_db": snr,
                  "error_s": err}).to_csv(out_dir / "stead_errors.csv", index=False)

    print(f"best on tuning half: n_sta={n_sta} n_lta={n_lta} threshold={thr}")
    print(metrics.round(3).to_string(index=False))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
