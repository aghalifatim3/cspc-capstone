configfile: "config.yaml"

shell.prefix("export PYTHONPATH=src; ")


rule all:
    input:
        "results/tables/stead_metrics.csv",
        "results/tables/stead_ci.csv",
        "results/tables/stead_snr_test.csv",
        "results/tables/ims_metrics.csv",
        "results/tables/ims_sensitivity.csv",
        "results/figures/stead_accuracy.png",
        "results/figures/ims_onset.png",


rule stead_detection:
    input:
        config["stead_dir"] + "/stead_sample.csv",
        config["stead_dir"] + "/stead_sample.hdf5",
    output:
        metrics="results/tables/stead_metrics.csv",
        errors="results/tables/stead_errors.csv",
        grid="results/tables/stead_grid.csv",
    shell:
        "python -m cspc.run_stead {config[stead_dir]} results/tables"


rule stead_confidence_intervals:
    input:
        data=config["stead_dir"] + "/stead_sample.hdf5",
        metrics="results/tables/stead_metrics.csv",
    output:
        "results/tables/stead_ci.csv",
    shell:
        "python -m cspc.run_stead_ci {config[stead_dir]} {input.metrics} {output}"


rule ims_detection:
    input:
        config["ims_features"],
    output:
        "results/tables/ims_metrics.csv",
    shell:
        "python -m cspc.run_ims {input} {output}"


rule ims_sensitivity:
    input:
        config["ims_features"],
    output:
        "results/tables/ims_sensitivity.csv",
    shell:
        "python -m cspc.run_ims_sensitivity {input} {output}"


rule figures:
    input:
        features=config["ims_features"],
        stead_metrics="results/tables/stead_metrics.csv",
        stead_errors="results/tables/stead_errors.csv",
        ims_metrics="results/tables/ims_metrics.csv",
    output:
        "results/figures/stead_accuracy.png",
        "results/figures/ims_onset.png",
    shell:
        "python -m cspc.plots {input.features} {input.stead_metrics} "
        "{input.stead_errors} {input.ims_metrics} results/figures"


# Optional, not part of `all`: rebuild the IMS feature table from the raw
# NASA files (download 1st_test from Kaggle into data/raw/ims/1st_test first).
rule ims_features_from_raw:
    input:
        "data/raw/ims/1st_test",
    output:
        "results/tables/ims_features_from_raw.csv",
    shell:
        "python -m cspc.ims_features {input} {output}"


# Optional, not part of `all`: redraw the STEAD sample from the full files
# (download merge.csv and merge.hdf5 from Kaggle into data/raw/stead/ first).
rule stead_sample_from_raw:
    input:
        csv="data/raw/stead/merge.csv",
        hdf5="data/raw/stead/merge.hdf5",
    output:
        csv="data/raw/stead_sample_rebuilt/stead_sample.csv",
        hdf5="data/raw/stead_sample_rebuilt/stead_sample.hdf5",
    shell:
        "python -m cspc.make_stead_sample {input.csv} {input.hdf5} data/raw/stead_sample_rebuilt"


rule stead_snr_test:
    input:
        "results/tables/stead_errors.csv",
    output:
        "results/tables/stead_snr_test.csv",
    shell:
        "python -m cspc.run_stead_test {input} {output}"
