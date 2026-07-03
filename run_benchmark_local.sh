#!/usr/bin/env bash
# Benchmark a CURRENT model against the Dunivin human gold standard.
# Requires: OSF files (gold_standard_coding.csv, passages.csv) in ./dunivin/ and your API key.
set -euo pipefail
export ANTHROPIC_API_KEY="${ANTHROPIC_API_KEY:?export ANTHROPIC_API_KEY=sk-... first}"
MODEL="${1:-claude-sonnet-4-6}"
RUNS="${2:-7}"
pip install -e . >/dev/null
python -m janus_validator.dunivin_code dunivin/passages.csv --model "$MODEL" --runs "$RUNS" \
    --out output/current-model
python - <<PY
from janus_validator.dunivin_benchmark import benchmark
import json
r=benchmark("dunivin/gold_standard_coding.csv","output/current-model/processed_responses.csv")
print(json.dumps({k:v for k,v in r.items() if k!="per_code_kappa"}, indent=2))
print("per-code:", json.dumps(r["per_code_kappa"], indent=2))
PY
