"""Figures for the paper, built from the CSV tables written by the pipeline."""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from cspc.run_ims import N_LTA, N_STA  # noqa: E402
from cspc.stalta import sta_lta  # noqa: E402


def plot_stead(metrics_csv, errors_csv, out_png):
    """Detection/hit rate per SNR tercile and distribution of P-pick errors."""
    m = pd.read_csv(metrics_csv)
    m = m[m["group"].str.startswith("snr_")]
    e = pd.read_csv(errors_csv)["error_s"].dropna().to_numpy()

    fig, ax = plt.subplots(1, 2, figsize=(10, 3.8))
    x = np.arange(len(m))
    ax[0].bar(x - 0.2, m["detection_rate"], 0.4, label="detected")
    ax[0].bar(x + 0.2, m["hit_rate"], 0.4, label="within 1 s of true P")
    ax[0].set_xticks(x)
    ax[0].set_xticklabels([f"{g[4:]}\n{lo:.0f}-{hi:.0f} dB" for g, lo, hi in
                           zip(m["group"], m["snr_min_db"], m["snr_max_db"])])
    ax[0].set_ylim(0, 1.05)
    ax[0].set_ylabel("fraction of earthquake traces")
    ax[0].set_xlabel("SNR tercile")
    ax[0].legend(loc="lower right")

    ax[1].hist(np.clip(e, -5, 5), bins=40, color="tab:gray")
    ax[1].axvline(0, color="k", lw=0.8)
    ax[1].set_xlabel("pick error: STA/LTA - true P (s), clipped to +-5 s")
    ax[1].set_ylabel("traces")
    fig.tight_layout()
    fig.savefig(out_png, dpi=150)
    plt.close(fig)


def plot_ims(features_csv, ims_csv, out_png, channels=(5, 7)):
    """RMS, kurtosis and STA/LTA ratio of the failing channels with the reference onset."""
    d = pd.read_csv(features_csv, parse_dates=["time"])
    m = pd.read_csv(ims_csv, parse_dates=["reference_onset"])
    fig, axes = plt.subplots(3, len(channels), figsize=(10, 7), sharex=True)
    for j, ch in enumerate(channels):
        ref = m.loc[m["channel"] == ch, "reference_onset"].iloc[0]
        ratio = sta_lta(d[f"rms_ch{ch}"].to_numpy(), N_STA, N_LTA)
        ratio[: N_LTA - 1] = np.nan
        rows = [(d[f"rms_ch{ch}"].to_numpy(), "RMS"),
                (d[f"kurt_ch{ch}"].to_numpy(), "kurtosis"),
                (ratio, "STA/LTA ratio")]
        for i, (y, label) in enumerate(rows):
            ax = axes[i, j]
            ax.plot(d["time"], y, lw=0.8)
            if pd.notna(ref):
                ax.axvline(ref, color="red", ls="--", lw=1,
                           label="kurtosis reference onset" if i == 0 else None)
            if i == 2:
                ax.axhline(3.0, color="gray", ls=":", lw=1, label="threshold 3")
                ax.legend(loc="upper left", fontsize=8)
            if i == 0:
                ax.set_title(f"channel {ch}")
                ax.legend(loc="upper left", fontsize=8)
            if j == 0:
                ax.set_ylabel(label)
    fig.autofmt_xdate()
    fig.tight_layout()
    fig.savefig(out_png, dpi=150)
    plt.close(fig)


def main(features_csv, stead_metrics, stead_errors, ims_metrics, out_dir):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    plot_stead(stead_metrics, stead_errors, out_dir / "stead_accuracy.png")
    plot_ims(features_csv, ims_metrics, out_dir / "ims_onset.png")


if __name__ == "__main__":
    main(*sys.argv[1:6])
