"""Draw the small STEAD sample shipped in data/sample/stead from the full STEAD files."""
import sys
from pathlib import Path

import h5py
import numpy as np
import pandas as pd


def make_sample(csv_path, h5_path, out_dir, n_eq=300, n_noise=100, seed=42):
    """Random earthquake traces (manual P picks if enough exist) plus noise traces."""
    df = pd.read_csv(csv_path, low_memory=False)
    eq = df[(df["trace_category"] == "earthquake_local") & df["p_arrival_sample"].notna()]
    manual = eq[eq["p_status"] == "manual"]
    pool = manual if len(manual) >= n_eq else eq
    noise = df[df["trace_category"] == "noise"]
    sample = pd.concat([pool.sample(n_eq, random_state=seed),
                        noise.sample(n_noise, random_state=seed)])

    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    with h5py.File(h5_path, "r") as src, h5py.File(out_dir / "stead_sample.hdf5", "w") as dst:
        for name in sample["trace_name"]:
            data = np.asarray(src["data/" + name], dtype="float32")
            dst.create_dataset("data/" + name, data=data, compression="gzip")
    sample.to_csv(out_dir / "stead_sample.csv", index=False)
    return sample


if __name__ == "__main__":
    make_sample(*sys.argv[1:4])
