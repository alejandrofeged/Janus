#!/usr/bin/env bash
# Real coding run. Requires your Anthropic API key. Run on your machine.
set -euo pipefail
export ANTHROPIC_API_KEY="${ANTHROPIC_API_KEY:?set your key first: export ANTHROPIC_API_KEY=sk-...}"
CORPUS=build/osmi2017_industry/corpus.json
MODEL="${1:-claude-sonnet-4-6}"

pip install -e . >/dev/null

# 1) first-pass coding over the full corpus
python -m janus_validator.coding "$CORPUS" --engine api --model "$MODEL" \
    --temperature 0 --out build/coding_real

# 2) reproducibility probe: recode a 20-doc slice 3x, same params
for r in 1 2 3; do
  python -m janus_validator.coding "$CORPUS" --engine api --model "$MODEL" \
      --temperature 0 --limit 20 --out "build/repro_run_$r"
done

echo "done. next: hand-code build/osmi2017_industry/gold/gold_template.json, then compute IAA."
