from __future__ import annotations

import argparse
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from .utils import load_config


TAIL_SCENARIOS = {
    "cysteine_rich_stress": {
        "cysteine_fraction": (0.08, 0.25),
        "length": (60, 600),
    },
    "high_charge_stress": {
        "net_charge_proxy": (50, 220),
        "charged_fraction": (0.25, 0.55),
    },
    "negative_charge_stress": {
        "net_charge_proxy": (-220, -50),
        "charged_fraction": (0.25, 0.55),
    },
    "long_protein_stress": {
        "length": (1200, 6000),
        "molecular_weight_proxy": (120000, 650000),
    },
    "aggregation_prone_stress": {
        "hydrophobic_fraction": (0.45, 0.75),
        "instability_proxy": (0.42, 0.85),
        "longest_homopolymer": (6, 18),
    },
    "low_complexity_stress": {
        "low_complexity_fraction": (0.32, 0.75),
        "longest_homopolymer": (5, 18),
    },
    "combined_tail_stress": {
        "hydrophobic_fraction": (0.42, 0.70),
        "charged_fraction": (0.25, 0.55),
        "low_complexity_fraction": (0.30, 0.70),
        "cysteine_fraction": (0.05, 0.20),
        "length": (900, 5000),
    },
}


def sample_between(rng: np.random.Generator, lo: float, hi: float, n: int):
    return rng.uniform(float(lo), float(hi), size=n)


def generate_tail_profiles(config_path: str, samples_per_scenario: int = 250) -> None:
    cfg = load_config(config_path)
    rng = np.random.default_rng(int(cfg["project"]["seed"]))

    df = pd.read_csv(cfg["paths"]["feature_table"])
    model_obj = joblib.load(cfg["paths"]["model_path"])
    feature_cols = model_obj["feature_columns"]

    numeric = df[feature_cols].apply(pd.to_numeric, errors="coerce")
    med = numeric.median(numeric_only=True)
    lo = numeric.quantile(0.01, numeric_only=True)
    hi = numeric.quantile(0.99, numeric_only=True)

    rows = []
    for scenario, overrides in TAIL_SCENARIOS.items():
        base = pd.DataFrame({
            col: sample_between(
                rng,
                lo.get(col, med.get(col, 0.0)),
                hi.get(col, med.get(col, 1.0)),
                samples_per_scenario,
            )
            for col in feature_cols
        })

        for col, bounds in overrides.items():
            if col in base.columns:
                base[col] = sample_between(rng, bounds[0], bounds[1], samples_per_scenario)

        base["tail_scenario"] = scenario
        rows.append(base)

    tail = pd.concat(rows, ignore_index=True)

    X_tail = tail[feature_cols].apply(pd.to_numeric, errors="coerce")
    pred = pd.DataFrame(model_obj["model"].predict(X_tail), columns=model_obj["label_columns"])

    out = pd.concat([tail[["tail_scenario"] + feature_cols], pred], axis=1)
    Path("results").mkdir(exist_ok=True)
    out.to_csv("results/tail_stress_profiles.csv", index=False)

    summary_rows = []
    for scenario, group in out.groupby("tail_scenario"):
        row = {"tail_scenario": scenario, "n": len(group)}
        for label in model_obj["label_columns"]:
            row[f"pred_prev__{label}"] = float(group[label].mean())
        summary_rows.append(row)

    summary = pd.DataFrame(summary_rows)
    summary.to_csv("results/tail_stress_summary.csv", index=False)

    print("[tail-sampler] Wrote results/tail_stress_profiles.csv")
    print("[tail-sampler] Wrote results/tail_stress_summary.csv")
    print(summary.round(3).to_string(index=False))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/default.yaml")
    parser.add_argument("--samples-per-scenario", type=int, default=250)
    args = parser.parse_args()
    generate_tail_profiles(args.config, args.samples_per_scenario)


if __name__ == "__main__":
    main()
