"""Per-snapshot RMS and kurtosis features from the raw IMS bearing files."""
import glob
import os

import numpy as np
import pandas as pd
from scipy.stats import kurtosis


def snapshot_features(a):
    """RMS and (Fisher) kurtosis of every channel of one snapshot."""
    a = np.asarray(a, dtype=float)
    out = {}
    for ch in range(a.shape[1]):
        x = a[:, ch]
        out[f"rms_ch{ch + 1}"] = float(np.sqrt(np.mean(x ** 2)))
        out[f"kurt_ch{ch + 1}"] = float(kurtosis(x))
    return out


def extract_features(raw_dir):
    """Feature table for every snapshot file in raw_dir, ordered by time."""
    files = sorted(f for f in glob.glob(os.path.join(raw_dir, "*")) if os.path.isfile(f))
    rows = []
    for f in files:
        a = pd.read_csv(f, sep=r"\s+", header=None).to_numpy()
        row = {"timestamp": os.path.basename(f)}
        row.update(snapshot_features(a))
        rows.append(row)
    feat = pd.DataFrame(rows)
    feat["time"] = pd.to_datetime(feat["timestamp"], format="%Y.%m.%d.%H.%M.%S")
    return feat


if __name__ == "__main__":
    import sys

    extract_features(sys.argv[1]).to_csv(sys.argv[2], index=False)
