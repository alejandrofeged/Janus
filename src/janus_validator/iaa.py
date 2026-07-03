"""Inter-coder agreement for multi-label qualitative coding.

Aligns two coders (human gold and LLM pass) on a shared document set and code
universe, then reports agreement. Because coding is multi-label, the default unit
is the (document x code) cell: each cell is a binary judgment of whether that code
applies to that document. This yields Cohen's kappa over all cells, per-code kappa
(so codes that coders apply inconsistently are visible), and a document-level
Jaccard overlap. The unit of analysis is configurable; the default is stated
explicitly in the report so it can be defended in the manuscript.
"""
from __future__ import annotations

import json
from pathlib import Path

from .metrics import cohen_kappa, krippendorff_alpha_nominal


def _doc_codes(coded_segments) -> dict[str, set]:
    out: dict[str, set] = {}
    for s in coded_segments:
        out.setdefault(s["doc_id"], set()).update(s.get("codes", []))
    return out


def agreement(human_segments, llm_segments, code_universe) -> dict:
    h = _doc_codes(human_segments)
    m = _doc_codes(llm_segments)
    docs = sorted(set(h) & set(m))
    if not docs:
        raise ValueError("no shared documents between the two coders")
    codes = sorted(code_universe)

    # (doc x code) binary vectors
    hv, mv = [], []
    for d in docs:
        for c in codes:
            hv.append(1 if c in h.get(d, set()) else 0)
            mv.append(1 if c in m.get(d, set()) else 0)

    overall_kappa = cohen_kappa(hv, mv)
    overall_alpha = krippendorff_alpha_nominal([hv, mv])

    per_code = {}
    for ci, c in enumerate(codes):
        hc = [hv[i] for i in range(ci, len(hv), len(codes))]
        mc = [mv[i] for i in range(ci, len(mv), len(codes))]
        if sum(hc) == 0 and sum(mc) == 0:
            per_code[c] = None  # never used by either coder
            continue
        try:
            per_code[c] = round(cohen_kappa(hc, mc), 3)
        except Exception:
            per_code[c] = None

    # document-level Jaccard
    jac = []
    for d in docs:
        a, b = h.get(d, set()), m.get(d, set())
        union = a | b
        jac.append(len(a & b) / len(union) if union else 1.0)

    used = [k for k in per_code.values() if k is not None]
    return {
        "unit_of_analysis": "document x code binary cells (default)",
        "documents_compared": len(docs),
        "code_universe_size": len(codes),
        "cohen_kappa_overall": round(overall_kappa, 3),
        "krippendorff_alpha_overall": round(overall_alpha, 3),
        "mean_per_code_kappa": round(sum(used) / len(used), 3) if used else None,
        "mean_document_jaccard": round(sum(jac) / len(jac), 3),
        "per_code_kappa": per_code,
    }


def run(human_path, llm_path, codebook_path, out_path="build/reliability_report.json"):
    human = json.loads(Path(human_path).read_text())
    llm = json.loads(Path(llm_path).read_text())
    codebook = json.loads(Path(codebook_path).read_text())
    universe = [c["code_id"] for c in codebook["codes"]]
    rep = agreement(human, llm, universe)
    Path(out_path).write_text(json.dumps(rep, indent=2))
    for k, v in rep.items():
        if k != "per_code_kappa":
            print(f"{k}: {v}")
    return rep


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser(description="Compute IAA between human gold and LLM coding.")
    p.add_argument("human", help="human-coded segments JSON (coder=human)")
    p.add_argument("llm", help="LLM-coded segments JSON")
    p.add_argument("codebook", help="shared codebook JSON")
    p.add_argument("--out", default="build/reliability_report.json")
    a = p.parse_args()
    run(a.human, a.llm, a.codebook, a.out)
