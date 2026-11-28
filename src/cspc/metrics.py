"""Accuracy metrics for onset detection."""
import numpy as np


def pick_errors(pred, true, fs=100.0):
    """Signed error in seconds (pred - true); NaN where nothing was detected."""
    pred = np.array([np.nan if p is None else p for p in pred], dtype=float)
    return (pred - np.asarray(true, dtype=float)) / fs


def summarize(errors, tol_s=1.0):
    """Detection rate, hit rate (|error| <= tol_s) and median absolute error."""
    e = np.asarray(errors, dtype=float)
    detected = ~np.isnan(e)
    hit = detected & (np.abs(e) <= tol_s)
    med = float(np.median(np.abs(e[detected]))) if detected.any() else float("nan")
    return {
        "n": int(len(e)),
        "detection_rate": float(detected.mean()),
        "hit_rate": float(hit.mean()),
        "median_abs_err_s": med,
    }


def false_alarm_rate(preds):
    """Fraction of noise-only traces on which the detector fired."""
    return float(np.mean([p is not None for p in preds]))
