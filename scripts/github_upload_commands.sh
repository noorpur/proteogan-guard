#!/usr/bin/env bash
set -euo pipefail
git init
git add README.md DATASET.md pyproject.toml LICENSE .gitignore Makefile
git add configs scripts src tests examples reports/references.md
git add data/raw/.gitkeep data/processed/.gitkeep models/.gitkeep results/.gitkeep
git add -f reports/analysis_report.md
git add -f results/metrics.csv results/per_label_metrics.csv results/tuning_results.csv results/label_imbalance.csv
git add -f results/gan_audit.csv results/overfit_audit_summary.csv results/overfit_audit_per_label.csv results/error_audit.csv results/example_agent_report.md
git commit -m "Add ProteoGAN-Guard"
git branch -M main
git remote add origin https://github.com/noorpur/proteogan-guard.git
git push -u origin main
