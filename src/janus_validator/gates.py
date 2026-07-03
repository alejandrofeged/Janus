"""JANUS quality gates and binding rules (Appendix B.2, B.3).

Every check returns a GateResult. The export decision is ALLOW iff every
applicable gate passes. This module is the operational meaning of the paper's
word "enforced": nothing here is advisory.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from jsonschema import Draft202012Validator

from .schemas import SCHEMA_REGISTRY


@dataclass
class GateResult:
    gate: str
    passed: bool
    findings: list[str] = field(default_factory=list)

    def __str__(self) -> str:
        mark = "PASS" if self.passed else "FAIL"
        head = f"[{mark}] {self.gate}"
        if self.findings:
            body = "\n".join(f"    - {f}" for f in self.findings)
            return f"{head}\n{body}"
        return head


# --------------------------------------------------------------------------- #
# Schema conformance (precondition for every downstream gate)
# --------------------------------------------------------------------------- #
def schema_gate(bundle: dict[str, Any]) -> GateResult:
    findings: list[str] = []
    checks = [
        ("codebook", bundle.get("codebook"), False),
        ("coded_segment", bundle.get("coded_segments", []), True),
        ("theme", bundle.get("themes", []), True),
        ("archetype", bundle.get("archetypes", []), True),
        ("review_report", bundle.get("review_reports", []), True),
        ("reference_report", bundle.get("reference_report"), False),
        ("pii_redaction_report", bundle.get("pii_redaction_report"), False),
        ("prompt_log", bundle.get("prompt_logs", []), True),
    ]
    for name, obj, is_list in checks:
        if obj is None:
            continue
        validator = Draft202012Validator(SCHEMA_REGISTRY[name])
        items = obj if is_list else [obj]
        for i, item in enumerate(items):
            for err in validator.iter_errors(item):
                loc = "/".join(str(p) for p in err.absolute_path) or "<root>"
                tag = f"{name}[{i}]" if is_list else name
                findings.append(f"{tag}: {loc}: {err.message}")
    return GateResult("schema_conformance", not findings, findings)


# --------------------------------------------------------------------------- #
# Helpers for reference resolution (codes may appear by code_id or label)
# --------------------------------------------------------------------------- #
def _code_index(codebook: dict[str, Any]) -> tuple[set[str], set[str]]:
    ids, labels = set(), set()
    for c in (codebook or {}).get("codes", []):
        if "code_id" in c:
            ids.add(c["code_id"])
        if "label" in c:
            labels.add(c["label"])
    return ids, labels


def _resolve_code(ref: str, ids: set[str], labels: set[str]) -> str | None:
    """Return 'id', 'label', or None. The schemas do not pin which is
    canonical, so we accept either and report the ambiguity elsewhere."""
    if ref in ids:
        return "id"
    if ref in labels:
        return "label"
    return None


# --------------------------------------------------------------------------- #
# Binding rule: Claim-Evidence Contract (B.2)
# --------------------------------------------------------------------------- #
def claim_evidence_gate(bundle: dict[str, Any]) -> GateResult:
    findings: list[str] = []
    seg_ids = {s.get("segment_id") for s in bundle.get("coded_segments", [])}
    ref_ok = _verified_references(bundle)

    for t in bundle.get("themes", []):
        support = list(t.get("supporting_segments", []))
        if not support:
            findings.append(f"theme {t.get('theme_id')} has no supporting_segments")
        for sid in support:
            if sid not in seg_ids:
                findings.append(f"theme {t.get('theme_id')} cites missing segment {sid}")

    for a in bundle.get("archetypes", []):
        support = list(a.get("supporting_evidence", []))
        if not support:
            findings.append(f"archetype {a.get('archetype_id')} has no supporting_evidence")
        for sid in support:
            if sid not in seg_ids and sid not in ref_ok:
                findings.append(f"archetype {a.get('archetype_id')} cites unresolved evidence {sid}")

    return GateResult("claim_evidence_contract", not findings, findings)


def _verified_references(bundle: dict[str, Any]) -> set[str]:
    rep = bundle.get("reference_report") or {}
    out = set()
    for it in rep.get("items", []):
        if it.get("found") and it.get("action") in {"accept", "replace"}:
            out.add(it.get("in_text_citation"))
    return out


# --------------------------------------------------------------------------- #
# Binding rule: Traceability  archetype -> theme -> code -> segment  (B.2)
# --------------------------------------------------------------------------- #
def traceability_gate(bundle: dict[str, Any]) -> GateResult:
    findings: list[str] = []
    codebook = bundle.get("codebook") or {}
    ids, labels = _code_index(codebook)
    segments = {s.get("segment_id"): s for s in bundle.get("coded_segments", [])}

    # every code referenced by a segment must resolve to the codebook
    ambiguous = False
    for s in bundle.get("coded_segments", []):
        for ref in s.get("codes", []):
            kind = _resolve_code(ref, ids, labels)
            if kind is None:
                findings.append(f"segment {s.get('segment_id')} uses code '{ref}' absent from codebook")
            elif kind == "label":
                ambiguous = True

    # every theme member_code resolves; every supporting segment actually
    # carries at least one of the theme's member codes
    for t in bundle.get("themes", []):
        members = t.get("member_codes", [])
        for ref in members:
            if _resolve_code(ref, ids, labels) is None:
                findings.append(f"theme {t.get('theme_id')} member_code '{ref}' absent from codebook")
        member_set = set(members)
        for sid in t.get("supporting_segments", []):
            seg = segments.get(sid)
            if seg and not (set(seg.get("codes", [])) & member_set):
                findings.append(
                    f"theme {t.get('theme_id')} claims segment {sid}, "
                    f"but that segment carries none of the theme's member_codes"
                )

    # archetype chain: each evidence segment resolves and carries a coded label
    for a in bundle.get("archetypes", []):
        for sid in a.get("supporting_evidence", []):
            seg = segments.get(sid)
            if seg is None:
                findings.append(f"archetype {a.get('archetype_id')} evidence {sid} is not a coded segment")
            elif not seg.get("codes"):
                findings.append(f"archetype {a.get('archetype_id')} evidence {sid} carries no codes")

    if ambiguous:
        findings.append(
            "AMBIGUITY: codes are referenced by label, not code_id; the normative "
            "schemas do not pin a canonical key. Recommend enforcing code_id references."
        )
    # ambiguity is a warning, not a hard fail, unless it caused an unresolved ref
    hard_fail = any(not f.startswith("AMBIGUITY") for f in findings)
    return GateResult("traceability", not hard_fail, findings)


# --------------------------------------------------------------------------- #
# The six enforced gates (Methods §8 / Appendix B.3)
# --------------------------------------------------------------------------- #
def privacy_gate(bundle: dict[str, Any]) -> GateResult:
    rep = bundle.get("pii_redaction_report")
    if not rep:
        return GateResult("privacy", False, ["pii_redaction_report is missing"])
    if not rep.get("actions"):
        return GateResult("privacy", False, ["pii_redaction_report has no recorded actions"])
    return GateResult("privacy", True)


def coding_gate(bundle: dict[str, Any], threshold: float = 0.8) -> GateResult:
    findings: list[str] = []
    if not bundle.get("codebook"):
        findings.append("codebook_v1 is missing")
    segs = bundle.get("coded_segments", [])
    if not segs:
        findings.append("no coded_segments present")
        return GateResult("coding", False, findings)
    validated = [s for s in segs if s.get("coder") in {"human", "hybrid"}]
    coverage = len(validated) / len(segs)
    if coverage < threshold:
        findings.append(
            f"human-validation coverage {coverage:.0%} below threshold {threshold:.0%}"
        )
    return GateResult("coding", not findings, findings)


def adversarial_gate(bundle: dict[str, Any]) -> GateResult:
    findings: list[str] = []
    for r in bundle.get("review_reports", []):
        if r.get("status") == "open" and r.get("severity") in {"high", "critical"}:
            findings.append(f"open {r.get('severity')} issue in {r.get('review_id')}")
    return GateResult("adversarial", not findings, findings)


def reference_gate(bundle: dict[str, Any]) -> GateResult:
    rep = bundle.get("reference_report")
    if not rep:
        return GateResult("reference", False, ["reference_report is missing"])
    findings: list[str] = []
    if rep.get("status") != "complete":
        findings.append(f"reference_report.status is '{rep.get('status')}', expected 'complete'")
    for it in rep.get("items", []):
        if not it.get("found") and it.get("action") not in {"replace", "remove"}:
            findings.append(
                f"unresolved citation '{it.get('in_text_citation')}' "
                f"(found={it.get('found')}, action={it.get('action')})"
            )
    return GateResult("reference", not findings, findings)


def disclosure_gate(bundle: dict[str, Any]) -> GateResult:
    box = bundle.get("ai_use_disclosure")
    if not box or not str(box).strip():
        return GateResult("disclosure", False, ["AI-use disclosure is absent"])
    return GateResult("disclosure", True)


ALL_GATES = [
    schema_gate,
    privacy_gate,
    coding_gate,
    traceability_gate,
    claim_evidence_gate,
    adversarial_gate,
    reference_gate,
    disclosure_gate,
]
