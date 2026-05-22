# Dataset and Reproducibility Notes

## Primary source

This project downloads reviewed protein records from UniProtKB through the UniProt REST API.

Default endpoint:

```text
https://rest.uniprot.org/uniprotkb/search
```

Default query:

```text
(reviewed:true) AND (organism_id:9606)
```

The default run requests up to 2,000 reviewed human protein sequences. The laptop configuration requests 400 records.

## Why UniProt?

UniProtKB provides curated protein sequence and annotation records. The project uses UniProt as a real public protein-sequence source for reproducible sequence-feature extraction.

## Features

ProteoGAN-Guard extracts sequence-derived features including length, amino-acid composition, hydrophobic fraction, charged fraction, aromatic fraction, cysteine fraction, proline/glycine fractions, net charge proxy at pH 7, low-complexity fraction, longest homopolymer run, N-linked glycosylation motif count, instability-like heuristic, molecular-weight proxy, and canonical residue fraction.

## Labels

Labels are deterministic triage labels derived from features. They are not clinical outcomes. The goal is to learn and audit a transparent protein developability triage policy.

## GAN component

The GAN is trained on normalized protein feature vectors. It generates synthetic feature profiles for stress-testing model behavior and feature-distribution coverage. It does not generate deployable protein sequences.

## Reproduce

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -e ".[dev]"
bash scripts/run_full_pipeline.sh configs/default.yaml
```

## GitHub-safe exclusions

```text
data/raw/*.tsv
data/processed/*.csv
models/*.joblib
models/*.pt
results/*.csv
results/*.md
reports/analysis_report.md
.venv/
```
