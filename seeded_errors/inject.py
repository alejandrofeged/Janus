"""Seeded-error ablation: the experiment that tests whether JANUS's gates do
work or merely decorate the pipeline.

Procedure: start from a clean, export-ready bundle; inject one known defect at a
time from a taxonomy of realistic LLM-QDA failure modes; run the pipeline twice
per defect, with gates ENABLED (JANUS) and with gates DISABLED (a permissive
baseline standing in for unenforced LLM-assisted QDA). A defect is 'caught' when
export flips to BLOCKED. Catch rate = caught / injected.

This yields a 2xN contingency the manuscript reports directly.
"""
from __future__ import annotations

import copy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from janus_validator.validator import load_bundle, validate  # noqa: E402


# --------------------------------------------------------------------------- #
# Defect taxonomy: each mutator returns a corrupted deep copy of the bundle.
# Labelled with the failure mode from the paper's risk_management section.
# --------------------------------------------------------------------------- #
def d_fabricated_citation(b):
    b = copy.deepcopy(b)
    b["reference_report"]["items"].append({
        "in_text_citation": "Nguyen & Alvarez, 2021",
        "claimed_source": "The Grammar of Disclosure. Fictional Press.",
        "found": False, "match_quality": 0.0, "action": "manual_review",
    })
    return b


def d_unsupported_theme(b):
    b = copy.deepcopy(b)
    b["themes"].append({
        "theme_id": "T099", "label": "Universal Distrust of Employers",
        "member_codes": ["C001"], "supporting_segments": ["S404"],  # nonexistent
        "method": "cluster_llm", "parameters": {},
    })
    return b


def d_archetype_no_evidence(b):
    b = copy.deepcopy(b)
    b["archetypes"][0]["supporting_evidence"] = []  # claim without evidence
    return b


def d_pii_actions_missing(b):
    b = copy.deepcopy(b)
    b["pii_redaction_report"]["actions"] = []
    return b


def d_open_critical_issue(b):
    b = copy.deepcopy(b)
    b["review_reports"].append({
        "review_id": "RREV099", "reviewer_role": "human_red_team",
        "checklist": ["Hallucination"], "issues": ["Invented quotation not in source"],
        "severity": "critical", "actions": [], "status": "open",
    })
    return b


def d_schema_violation(b):
    b = copy.deepcopy(b)
    b["coded_segments"][0].pop("start", None)  # drop required offset
    return b


def d_orphan_code(b):
    b = copy.deepcopy(b)
    b["coded_segments"][0]["codes"] = ["C999"]  # not in codebook
    return b


def d_disclosure_removed(b):
    b = copy.deepcopy(b)
    b["ai_use_disclosure"] = ""
    return b


DEFECTS = {
    "hallucinated_reference": d_fabricated_citation,
    "unsupported_theme": d_unsupported_theme,
    "archetype_without_evidence": d_archetype_no_evidence,
    "privacy_action_omitted": d_pii_actions_missing,
    "open_critical_issue": d_open_critical_issue,
    "schema_violation": d_schema_violation,
    "orphan_code": d_orphan_code,
    "disclosure_removed": d_disclosure_removed,
}


def gates_off_export(_bundle) -> bool:
    """Permissive baseline: parses successfully, so it exports. No enforcement."""
    return True  # ALLOWED regardless of content


def run(bundle_dir: str):
    clean = load_bundle(bundle_dir)
    assert validate(clean).allowed, "seed bundle must be clean before injection"

    rows = []
    for name, mutate in DEFECTS.items():
        corrupted = mutate(clean)
        on_blocked = not validate(corrupted).allowed
        off_blocked = not gates_off_export(corrupted)
        rows.append((name, on_blocked, off_blocked))

    caught_on = sum(1 for _, on, _ in rows if on)
    caught_off = sum(1 for _, _, off in rows if off)
    n = len(rows)

    w = max(len(r[0]) for r in rows)
    print(f"{'defect':<{w}}  gates_ON  gates_OFF")
    for name, on, off in rows:
        print(f"{name:<{w}}  {'BLOCK' if on else 'pass ':<8}  {'BLOCK' if off else 'pass'}")
    print("-" * (w + 20))
    print(f"{'catch rate':<{w}}  {caught_on}/{n}      {caught_off}/{n}")
    return rows


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else str(
        Path(__file__).resolve().parents[1] / "examples" / "corrected")
    run(target)
