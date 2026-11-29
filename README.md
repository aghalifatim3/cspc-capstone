# Can STA/LTA find the onset? From earthquakes to failing bearings

Capstone project for *Computer Science for Physics and Chemistry* (UFAZ).

**Team:** Fatma Aghaliyeva, Mirjalal Ahadov, Nigar Ismayilova, Ayan Ahmadzada

## What this project does

STA/LTA is one of the simplest event detectors: it compares the recent signal energy (short window, STA) with the background energy (long window, LTA) and raises a flag when the ratio jumps. It was designed for seismology. We ask:

> How accurately can a simple energy-ratio detector (STA/LTA) detect the onset of an event in noisy vibration signals, and does its accuracy transfer from seismic P-waves (STEAD) to bearing degradation (IMS)?

We measure the accuracy on earthquake recordings, where the true P-wave arrival is known, and then apply the same detector, without re-tuning it, to a bearing run-to-failure experiment.

## Datasets

| Dataset | Used for | Ground truth |
|---|---|---|
| [STEAD](https://www.kaggle.com/datasets/isevilla/stanford-earthquake-dataset-stead) | P-wave onset in 60 s, 100 Hz, three-component seismograms | Manually picked P arrival (`p_arrival_sample`) |
| [IMS bearing data, 1st test](https://www.kaggle.com/datasets/vinayak123tyagi/bearing-dataset) | Degradation onset in 2156 one-second vibration snapshots (20 kHz, 8 channels) from 22 Oct to 25 Nov 2003 | None, so a kurtosis-based reference onset is defined (see below) |

The full datasets are too big for a repository (STEAD alone is about 98 GB), so the repository ships two small samples in `data/sample/`:

- `data/sample/stead/`: 300 earthquake traces (manual P picks only) and 100 noise traces, drawn at random (seed 42) from the full STEAD files.
- `data/sample/ims/ims_features.csv`: RMS and kurtosis of every channel for each of the 2156 snapshots (the full dataset, all three tests, is about 6.5 GB).

IMS details: there are two accelerometers per bearing, so channels 1-2 belong to bearing 1, 3-4 to bearing 2, 5-6 to bearing 3 and 7-8 to bearing 4. In the first test, bearing 3 ended with an inner-race defect and bearing 4 with a roller-element defect; bearings 1 and 2 have no reported defect. Snapshots are normally 10 minutes apart, but the series has 24 gaps longer than 15 minutes, the longest about 6.2 days.

## Method in brief

- **STA/LTA** (`src/cspc/stalta.py`, implemented from scratch): ratio of the mean energy in a short trailing window to that in a long trailing window. The onset is the first sample where the ratio exceeds a threshold.
- **STEAD:** window lengths and threshold are tuned on a random half of the traces (best hit rate, with at most 5 % false alarms on noise) and the results are reported on the other half. Confidence intervals come from a bootstrap. A chi-square test and a Fisher exact test check whether the hit rate depends on the signal-to-noise ratio.
- **IMS:** the detector is not re-tuned. The STA:LTA ratio found on STEAD (25:400, i.e. 1:16) is applied to the RMS time series (6 and 96 snapshots, about 1 h and 16 h at the usual 10-minute spacing; the windows count snapshots, not time). Because there is no ground truth, we compare the detector with a reference onset from a different statistic: the first run of 3 consecutive snapshots whose kurtosis exceeds the median plus 8 robust standard deviations (MAD) of the first 1000 snapshots.

## Main results

STEAD, test half (150 earthquake and 50 noise traces), STA = 25, LTA = 400 samples, threshold 8.5:

| Metric | Estimate | 95 % CI |
|---|---|---|
| Detection rate | 0.847 | 0.787 to 0.900 |
| Hit rate (within 1 s of the true P, over all earthquake traces) | 0.753 | 0.687 to 0.820 |
| False-alarm rate on noise | 0.120 | 0.040 to 0.220 |

The hit rate grows with the signal-to-noise ratio: 0.50 (lowest SNR tercile), 0.78 (middle), 0.98 (highest). A chi-square test rejects independence of hit rate and SNR tercile (chi2 = 31.3, 2 d.f., p = 1.6e-7), and a Fisher exact test between the lowest and highest tercile gives p = 1.8e-8.

IMS, 1st test: on channel 5 (bearing 3, inner-race defect) the transferred detector fires only at the very end of the test (25 Nov), about 80 hours after the kurtosis reference onset (22 Nov), and only for low thresholds. On channel 7 (bearing 4, roller-element defect) the energy ratio never rises above the level of the healthy channels. Healthy channels 1 and 3 stay silent. The conclusion holds for other window lengths (`results/tables/ims_sensitivity.csv`).

So the detector works well on sudden events like earthquakes, but the slow, gradual degradation of a bearing is absorbed by the long window.

Figures are in `results/figures/`, tables in `results/tables/`.

## Setup

```bash
git clone https://github.com/aghalifatim3/cspc-capstone.git
cd cspc-capstone
conda env create -f environment.yml
conda activate cspc
```

## Reproduce the results

```bash
snakemake --cores 1 --forceall
```

This rebuilds every table and figure from the samples in `data/sample/` in a few seconds. `--forceall` regenerates everything even if the outputs already exist.

Run the tests with:

```bash
pytest
```

### Optional: rebuild the IMS feature table from the raw files

Download the `1st_test` folder of the IMS dataset from Kaggle into `data/raw/ims/1st_test`, then run:

```bash
snakemake --cores 1 results/tables/ims_features_from_raw.csv
```

### Optional: redraw the STEAD sample from the full files

Download `merge.csv` and `merge.hdf5` from the STEAD page on Kaggle into `data/raw/stead/`, then run:

```bash
snakemake --cores 1 data/raw/stead_sample_rebuilt/stead_sample.csv
```

The sample is written to `data/raw/stead_sample_rebuilt/` so that it never overwrites the committed one.

## Repository layout

```
Snakefile            pipeline: samples -> tables -> figures
config.yaml          input paths
environment.yml      pinned conda environment
src/cspc/            stalta, io, metrics, reference, run_stead, run_stead_ci,
                     run_stead_test, ims_features, run_ims, run_ims_sensitivity,
                     make_stead_sample, plots
tests/               pytest tests
data/sample/         small samples of STEAD and IMS (committed)
results/             generated tables and figures
```

## AI usage

AI tools were used during this project mainly to improve the writing, correct grammar and make some concepts easier to understand. They also helped with organizing and presenting the paper. However, the dataset selection, coding, experiments, analysis and interpretation of the results were carried out by the project team. All AI-generated suggestions were reviewed and checked before being included in the final paper. The team takes full responsibility for the submitted work.

## Team Contributions

| Team Member | Contributions |
|---|---|
| Fatma Aghaliyeva | Implementation of the STA/LTA detection algorithm, parameter selection, STEAD detection analysis, and related unit tests. |
| Mirjalal Ahadov | Dataset loading and preprocessing, STEAD sample preparation, detection metrics, and bootstrap confidence interval analysis. |
| Nigar Ismayilova | IMS feature extraction, RMS and kurtosis calculations, reference onset definition, and related tests. |
| Ayan Ahmadzada | Application of the STEAD-trained detector to IMS data, sensitivity analysis, result visualization, and related tests. |

## License

See `LICENSE`.
