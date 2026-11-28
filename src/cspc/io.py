"""Loading the STEAD sample."""
from pathlib import Path

import h5py
import numpy as np
import pandas as pd


def load_stead(sample_dir):
    """Metadata table and the demeaned vertical (Z) channel of every trace.

    STEAD channel order is E, N, Z; P-waves are strongest on Z (index 2).
    """
    sample_dir = Path(sample_dir)
    meta = pd.read_csv(sample_dir / "stead_sample.csv")
    signals = {}
    with h5py.File(sample_dir / "stead_sample.hdf5", "r") as f:
        for name in meta["trace_name"]:
            x = np.asarray(f["data/" + name], dtype=float)[:, 2]
            signals[name] = x - x.mean()
    return meta, signals
