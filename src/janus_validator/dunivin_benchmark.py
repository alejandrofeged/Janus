"""Benchmark LLM coding against the Dunivin (2025) human gold standard.

Reproduces the paper's per-code reliability design: align an LLM coding output
with the human gold on passage id, treat each of the 9 codes as a binary
judgment, and compute Cohen's kappa per code plus summary statistics. Running
this over the released output configurations reproduces the paper's headline
numbers using janus_validator's own kappa implementation, which both provides a
validated reliability benchmark and cross-checks the metric code against a
published result.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from .metrics import cohen_kappa

CODES = [
    "Scholar", "Activist", "Monumental Memorialization", "Mention of Scholarly Work",
    "Social/Political Advocacy", "Coalition Building", "Out of the Mouth of Academics",
    "Out of the Mouth of Activists", "Collective Synecdoche",
]


def _binarize(df: pd.DataFrame) -> pd.DataFrame:
    out = df[["id"]].copy()
    for c in CODES:
        col = pd.to_numeric(df[c], errors="coerce").fillna(0)
        out[c] = (col > 0.5).astype(int)
    return out


def benchmark(gold_csv: str, llm_csv: str, test_ids=range(9, 120)) -> dict:
    gold = _binarize(pd.read_csv(gold_csv))
    llm = _binarize(pd.read_csv(llm_csv))
    merged = gold.merge(llm, on="id", suffixes=("_gold", "_llm"))
    if test_ids is not None:
        merged = merged[merged["id"].isin(set(test_ids))]
    if merged.empty:
        raise ValueError("no shared ids between gold and LLM output")

    per_code, flat_g, flat_m = {}, [], []
    for c in CODES:
        g = merged[f"{c}_gold"].tolist()
        m = merged[f"{c}_llm"].tolist()
        flat_g += g
        flat_m += m
        try:
            per_code[c] = round(cohen_kappa(g, m), 3)
        except Exception:
            per_code[c] = None

    vals = [v for v in per_code.values() if v is not None]
    return {
        "n_passages": len(merged),
        "overall_cell_kappa": round(cohen_kappa(flat_g, flat_m), 3),
        "mean_per_code_kappa": round(sum(vals) / len(vals), 3),
        "codes_kappa_ge_0.79": sum(1 for v in vals if v >= 0.79),
        "codes_kappa_ge_0.60": sum(1 for v in vals if v >= 0.60),
        "per_code_kappa": per_code,
    }


def sweep(gold_csv: str, output_dir: str) -> pd.DataFrame:
    rows = []
    for cfg in sorted(Path(output_dir).glob("*/processed_responses.csv")):
        name = cfg.parent.name
        r = benchmark(gold_csv, str(cfg))
        rows.append({
            "config": name,
            "mean_kappa": r["mean_per_code_kappa"],
            "overall_kappa": r["overall_cell_kappa"],
            "kappa>=0.79": r["codes_kappa_ge_0.79"],
            "kappa>=0.60": r["codes_kappa_ge_0.60"],
        })
    return pd.DataFrame(rows).sort_values("mean_kappa", ascending=False)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("gold_csv")
    p.add_argument("output_dir")
    a = p.parse_args()
    df = sweep(a.gold_csv, a.output_dir)
    print(df.to_string(index=False))
