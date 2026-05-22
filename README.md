# ProteoGAN-Guard

**ProteoGAN-Guard** is a reproducible protein developability and risk-triage agent with a feature-space GAN audit. It downloads real reviewed protein sequences from UniProt, extracts sequence-derived developability features, derives transparent triage labels, tunes a multi-label classifier, trains a GAN-style synthetic feature generator, checks overfitting/leakage, and writes auditable reports.

## Clinical-use boundary

ProteoGAN-Guard is **research support and expert-review triage software only**. It is not a medical device, diagnostic system, treatment-selection system, replacement for experimental assays, or autonomous protein therapeutic design system.

The GAN component generates **feature profiles**, not deployable protein sequences. It is used to stress-test triage behavior and explore feature-distribution coverage, not to prescribe wet-lab synthesis candidates.

## What makes this serious

The pipeline includes real public UniProt reviewed protein sequences, deterministic dataset provenance, train/tune/test splits, multi-label Random Forest tuning, class-imbalance diagnostics, rule-only safety checks separated from model-learned labels, feature-space GAN training, synthetic-feature quality and memorization audit, leakage-sensitive feature ablation, accession-order holdout, error audit, and agent reports for FASTA/protein sequences.

## Labels

Model-learned triage labels:

- `label_developability_caution`
- `label_aggregation_caution`
- `label_charge_extreme`
- `label_low_complexity_caution`
- `label_cysteine_rich`
- `label_length_caution`

Rule-only safety checks:

- `label_noncanonical_residue_present`
- `label_stop_or_gap_present`

## Quick start

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -e ".[dev]"
bash scripts/run_full_pipeline.sh configs/default.yaml
```

Fast laptop run:

```bash
bash scripts/run_laptop_pipeline.sh
```

## Use the agent

```bash
python3 -m proteogan_guard.agent score \
  --config configs/default.yaml \
  --input examples/example_protein.fasta \
  --output results/example_agent_report.md
```

## Key outputs

```text
data/processed/protein_features.csv
models/developability_model.joblib
models/feature_gan.pt
results/metrics.csv
results/per_label_metrics.csv
results/tuning_results.csv
results/label_imbalance.csv
results/gan_audit.csv
results/overfit_audit_summary.csv
results/error_audit.csv
reports/analysis_report.md
```


## Synthetic tail stress testing

In addition to the feature-space GAN, ProteoGAN-Guard includes a synthetic tail sampler. The GAN learns broad feature-distribution structure, while the tail sampler deliberately creates rare stress-test profiles for cysteine-rich, high-charge, long-protein, low-complexity, aggregation-prone, and combined-risk scenarios.

These synthetic profiles are not real proteins and are not synthesis candidates. They are used to test whether the triage model behaves sensibly in rare feature regions that a vanilla GAN may under-sample.


## Intended use

ProteoGAN-Guard is intended for protein developability triage, educational analysis, and preclinical validation planning. It combines UniProt-derived protein features, tuned multi-label risk modeling, GAN-based feature-profile stress testing, targeted synthetic tail stress tests, leakage checks, and reproducible reporting.

The system is designed to support expert review. It is not clinically validated and must not be used for diagnosis, treatment selection, therapeutic candidate approval, wet-lab synthesis decisions, or autonomous clinical decision-making.

## Synthetic tail stress testing

In addition to the feature-space GAN, ProteoGAN-Guard includes a synthetic tail sampler. The GAN learns broad feature-distribution structure, while the tail sampler deliberately creates rare stress-test profiles for cysteine-rich, high-charge, long-protein, low-complexity, aggregation-prone, and combined-risk scenarios.

These synthetic profiles are not real proteins and are not synthesis candidates. They are used to test whether the triage model behaves sensibly in rare feature regions that a vanilla GAN may under-sample.

## Important interpretation

High model performance means the model reproduces transparent sequence-based triage labels on held-out proteins. It does not prove clinical validity, therapeutic efficacy, immunogenicity safety, manufacturability, or regulatory readiness. Real clinical translation would require expert-adjudicated labels, external locked validation, assay data, calibration, audit trails, risk management, and regulatory review.
