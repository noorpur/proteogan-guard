#!/usr/bin/env bash
set -euo pipefail
CONFIG="${1:-configs/default.yaml}"
python3 -m proteogan_guard.data --config "$CONFIG"
python3 -m proteogan_guard.features --config "$CONFIG"
python3 -m proteogan_guard.tune --config "$CONFIG"
python3 -m proteogan_guard.diagnostics --config "$CONFIG"
python3 -m proteogan_guard.train --config "$CONFIG"
python3 -m proteogan_guard.gan --config "$CONFIG"
python3 -m proteogan_guard.tail_sampler --config "$CONFIG" --samples-per-scenario 250
python3 -m proteogan_guard.overfit_audit --config "$CONFIG"
python3 -m proteogan_guard.agent score --config "$CONFIG" --input examples/example_protein.fasta --output results/example_agent_report.md
python3 -m proteogan_guard.report --config "$CONFIG"
