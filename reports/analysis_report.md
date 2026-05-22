# Analysis Report: ProteoGAN-Guard

## Executive summary

ProteoGAN-Guard downloads reviewed UniProt protein sequences, extracts sequence-derived developability features, tunes a multi-label triage model, trains a feature-space GAN for synthetic stress testing, and audits class imbalance, overfitting, leakage, memorization, and error modes.

## Clinical-use boundary

This project is research support and expert-review triage software only. It is not a medical device, diagnostic system, treatment-selection system, therapeutic-design certification system, or wet-lab synthesis recommendation system.

## Dataset

- Protein rows: 2,000
- Median length: 466.0

## Tuning results

|   n_estimators |   max_depth |   min_samples_leaf |   micro_f1 |   macro_f1 |   sample_f1 |   mean_label_accuracy |   n_folds |
|----------------|-------------|--------------------|------------|------------|-------------|-----------------------|-----------|
|            400 |         nan |                  2 |      0.989 |      0.985 |       0.488 |                 0.997 |         5 |
|            400 |          12 |                  2 |      0.989 |      0.985 |       0.488 |                 0.997 |         5 |
|            400 |          24 |                  2 |      0.989 |      0.985 |       0.488 |                 0.997 |         5 |
|            200 |          12 |                  2 |      0.989 |      0.984 |       0.488 |                 0.997 |         5 |
|            400 |         nan |                  4 |      0.988 |      0.984 |       0.488 |                 0.997 |         5 |
|            400 |          24 |                  4 |      0.988 |      0.984 |       0.488 |                 0.997 |         5 |
|            200 |         nan |                  4 |      0.988 |      0.984 |       0.488 |                 0.997 |         5 |
|            200 |          12 |                  4 |      0.988 |      0.984 |       0.488 |                 0.997 |         5 |
|            200 |          24 |                  4 |      0.988 |      0.984 |       0.488 |                 0.997 |         5 |
|            200 |         nan |                  2 |      0.989 |      0.984 |       0.488 |                 0.997 |         5 |

## Held-out performance

|   n_rows |   n_train |   n_test |   n_labels |   micro_f1 |   macro_f1 |   sample_f1 |   mean_label_accuracy | stratified_split_used   |   best_n_estimators |   best_max_depth |   best_min_samples_leaf |
|----------|-----------|----------|------------|------------|------------|-------------|-----------------------|-------------------------|---------------------|------------------|-------------------------|
|     2000 |      1500 |      500 |          5 |      0.983 |      0.978 |       0.477 |                 0.996 | False                   |                 400 |              nan |                       2 |

## Per-label performance

| label                        |   support |   accuracy |   precision |   recall |    f1 |
|------------------------------|-----------|------------|-------------|----------|-------|
| label_aggregation_caution    |       114 |      0.998 |       1     |    0.991 | 0.996 |
| label_charge_extreme         |        48 |      0.984 |       0.976 |    0.854 | 0.911 |
| label_low_complexity_caution |       111 |      0.998 |       1     |    0.991 | 0.995 |
| label_cysteine_rich          |        13 |      1     |       1     |    1     | 1     |
| label_length_caution         |        50 |      0.998 |       0.98  |    1     | 0.99  |

## Label imbalance diagnostics

| label                              | role                   |   positives |   negatives |   prevalence |   neg_to_pos_ratio | status      |
|------------------------------------|------------------------|-------------|-------------|--------------|--------------------|-------------|
| label_aggregation_caution          | model_label            |         471 |        1529 |       0.2355 |             3.2463 | represented |
| label_charge_extreme               | model_label            |         200 |        1800 |       0.1    |             9      | represented |
| label_low_complexity_caution       | model_label            |         445 |        1555 |       0.2225 |             3.4944 | represented |
| label_cysteine_rich                | model_label            |          49 |        1951 |       0.0245 |            39.8163 | imbalanced  |
| label_length_caution               | model_label            |         215 |        1785 |       0.1075 |             8.3023 | represented |
| label_developability_caution       | rule_only_safety_check |        1051 |         949 |       0.5255 |             0.9029 | represented |
| label_noncanonical_residue_present | rule_only_safety_check |           2 |        1998 |       0.001  |           999      | very_rare   |
| label_stop_or_gap_present          | rule_only_safety_check |           0 |        2000 |       0      |           inf      | absent      |

Rule-only safety checks are reported but excluded from model F1 because they are deterministic data-quality/safety flags, not learnable labels in this benchmark.

## GAN feature-profile audit

|   n_real |   n_synthetic |   nearest_neighbor_distance_mean |   nearest_neighbor_distance_min |   mean_abs_feature_mean_shift_scaled |   mean_abs_feature_std_shift_scaled |   mean_abs_label_prevalence_shift |   real_prev__label_aggregation_caution |   synthetic_prev__label_aggregation_caution |   real_prev__label_charge_extreme |   synthetic_prev__label_charge_extreme |   real_prev__label_low_complexity_caution |   synthetic_prev__label_low_complexity_caution |   real_prev__label_cysteine_rich |   synthetic_prev__label_cysteine_rich |   real_prev__label_length_caution |   synthetic_prev__label_length_caution |
|----------|---------------|----------------------------------|---------------------------------|--------------------------------------|-------------------------------------|-----------------------------------|----------------------------------------|---------------------------------------------|-----------------------------------|----------------------------------------|-------------------------------------------|------------------------------------------------|----------------------------------|---------------------------------------|-----------------------------------|----------------------------------------|
|     2000 |          1000 |                           3.1521 |                          1.5316 |                               0.1927 |                              0.3555 |                            0.0628 |                                 0.2355 |                                       0.121 |                               0.1 |                                  0.064 |                                    0.2225 |                                          0.116 |                           0.0245 |                                     0 |                            0.1075 |                                  0.075 |

The GAN generates feature profiles, not deployable sequences. Nearest-neighbor and feature-shift metrics are used to check synthetic-profile coverage and memorization risk.

## Overfitting and leakage audit

| audit                     |   n_train |   n_test |   micro_f1 |   macro_f1 |   sample_f1 |   macro_f1_ci_low |   macro_f1_ci_mid |   macro_f1_ci_high | removed_features                                                                                                                                                |
|---------------------------|-----------|----------|------------|------------|-------------|-------------------|-------------------|--------------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------|
| random_stratified_holdout |      1500 |      500 |      0.983 |      0.978 |       0.477 |             0.961 |             0.978 |               0.99 | nan                                                                                                                                                             |
| accession_order_holdout   |      1500 |      500 |      0.983 |      0.969 |       0.523 |           nan     |           nan     |             nan    | nan                                                                                                                                                             |
| leakage_feature_ablation  |      1500 |      500 |      0.754 |      0.786 |       0.343 |           nan     |           nan     |             nan    | length;hydrophobic_fraction;charged_fraction;net_charge_proxy;low_complexity_fraction;cysteine_fraction;longest_homopolymer;glyco_motif_count;instability_proxy |

The leakage-feature ablation removes direct triage-policy features. A large performance drop means the model is mostly reproducing transparent triage policy rather than discovering independent clinical truth.

## Error audit

| accession   | protein_name                                                                                                                                                                                                                               |   length | label                        |   actual |   predicted |
|-------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|----------|------------------------------|----------|-------------|
| Q15643      | Thyroid receptor-interacting protein 11 (TR-interacting protein 11) (TRIP-11) (Clonal evolution-related gene on chromosome 14 protein) (Golgi-associated microtubule-binding protein 210) (GMAP-210) (Trip230)                             |     1979 | label_charge_extreme         |        0 |           1 |
| Q86VV8      | Rotatin                                                                                                                                                                                                                                    |     2226 | label_charge_extreme         |        1 |           0 |
| P35914      | Hydroxymethylglutaryl-CoA lyase, mitochondrial (HL) (HMG-CoA lyase) (EC 4.1.3.4) (3-hydroxy-3-methylglutarate-CoA lyase)                                                                                                                   |      325 | label_low_complexity_caution |        1 |           0 |
| Q92752      | Tenascin-R (TN-R) (Janusin) (Restrictin)                                                                                                                                                                                                   |     1358 | label_charge_extreme         |        1 |           0 |
| P21675      | Transcription initiation factor TFIID subunit 1 (EC 2.3.1.48) (EC 2.7.11.1) (Cell cycle gene 1 protein) (TBP-associated factor 250 kDa) (p250) (Transcription initiation factor TFIID 250 kDa subunit) (TAF(II)250) (TAFII-250) (TAFII250) |     1893 | label_charge_extreme         |        1 |           0 |
| Q13255      | Metabotropic glutamate receptor 1 (mGluR1)                                                                                                                                                                                                 |     1194 | label_length_caution         |        0 |           1 |
| P42566      | Epidermal growth factor receptor substrate 15 (Protein Eps15) (Protein AF-1p)                                                                                                                                                              |      896 | label_charge_extreme         |        1 |           0 |
| Q6ULP2      | Aftiphilin                                                                                                                                                                                                                                 |      936 | label_charge_extreme         |        1 |           0 |
| Q8IY95      | Transmembrane protein 192                                                                                                                                                                                                                  |      271 | label_aggregation_caution    |        1 |           0 |
| P16112      | Aggrecan core protein (Cartilage-specific proteoglycan core protein) (CSPCP) (Chondroitin sulfate proteoglycan core protein 1) (Chondroitin sulfate proteoglycan 1) [Cleaved into: Aggrecan core protein 2]                                |     2530 | label_charge_extreme         |        1 |           0 |
| O15399      | Glutamate receptor ionotropic, NMDA 2D (GluN2D) (EB11) (Glutamate [NMDA] receptor subunit epsilon-4) (N-methyl D-aspartate receptor subtype 2D) (NMDAR2D) (NR2D)                                                                           |     1336 | label_charge_extreme         |        1 |           0 |

## Practical interpretation

Strong performance supports use as a reproducible expert-review triage and stress-testing project. It does not establish clinical validity. Advancing toward regulated or clinical use would require expert-adjudicated labels, external locked validation, assay data, calibration, audit trails, risk management, and regulatory review.

## Reproducibility

All major steps are scripted in `scripts/run_full_pipeline.sh`. Dataset provenance is documented in `DATASET.md`. Generated datasets, models, and reports are intentionally ignored by Git unless explicitly staged as final artifacts.