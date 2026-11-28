import numpy as np

from cspc.ims_features import extract_features, snapshot_features


def test_snapshot_features_gaussian():
    a = np.random.default_rng(0).normal(0, 2, (20000, 8))
    f = snapshot_features(a)
    assert len(f) == 16
    assert abs(f["rms_ch1"] - 2.0) < 0.1
    assert abs(f["kurt_ch1"]) < 0.2


def test_extract_features_orders_by_time(tmp_path):
    rng = np.random.default_rng(1)
    for name in ["2003.10.22.12.09.13", "2003.10.22.12.06.24"]:
        np.savetxt(tmp_path / name, rng.normal(0, 1, (100, 8)), delimiter="\t")
    feat = extract_features(str(tmp_path))
    assert feat.shape == (2, 18)
    assert feat["time"].is_monotonic_increasing
