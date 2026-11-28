import h5py
import numpy as np
import pandas as pd

from cspc.make_stead_sample import make_sample


def test_make_sample_picks_manual_earthquakes_and_noise(tmp_path):
    rng = np.random.default_rng(0)
    rows = []
    for i in range(20):
        rows.append({"trace_name": f"eq{i}", "trace_category": "earthquake_local",
                     "p_arrival_sample": 500.0, "p_status": "manual" if i < 12 else "automatic"})
    for i in range(10):
        rows.append({"trace_name": f"no{i}", "trace_category": "noise",
                     "p_arrival_sample": np.nan, "p_status": np.nan})
    pd.DataFrame(rows).to_csv(tmp_path / "merge.csv", index=False)
    with h5py.File(tmp_path / "merge.hdf5", "w") as f:
        for r in rows:
            f.create_dataset("data/" + r["trace_name"], data=rng.normal(size=(6000, 3)))

    s = make_sample(tmp_path / "merge.csv", tmp_path / "merge.hdf5", tmp_path / "out",
                    n_eq=5, n_noise=3)
    assert (s["trace_category"] == "earthquake_local").sum() == 5
    assert (s["trace_category"] == "noise").sum() == 3
    assert set(s.loc[s["trace_category"] == "earthquake_local", "p_status"]) == {"manual"}
    with h5py.File(tmp_path / "out" / "stead_sample.hdf5") as f:
        assert len(f["data"]) == 8
        assert f["data/" + s["trace_name"].iloc[0]].shape == (6000, 3)
