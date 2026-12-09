"""Ingest the OSMI 2017 Mental Health in Tech survey into a JANUS-ready corpus.

Selects designated free-text fields, attaches the metadata JANUS Phase-1 requires
(doc_id, source, license, consent_status, anonymization_notes), runs a lightweight
PII scan, and emits (a) a corpus of documents ready for the coding stage and (b) a
pii_redaction_report artefact. Nothing here interprets or codes; that is the
human-plus-LLM stage downstream.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

import pandas as pd

LICENSE = "CC BY-SA 4.0"  # OSMI official license; corrects the paper's 'CC BY 4.0'
SOURCE = "OSMI Mental Health in Tech Survey 2017 (osmihelp.org/research.html)"

# Free-text fields, keyed by a short field_id. Chosen for narrative density.
FIELDS = {
    "employer_conversation": "Describe the conversation you had with your employer about your mental health, including their reactions and what actions were taken to address your mental health issue/questions.",
    "coworker_conversation": "Describe the conversation with coworkers you had about your mental health including their reactions.",
    "unsupportive_response": "Describe the circumstances of the badly handled or unsupportive response.",
    "industry_improvement": "Briefly describe what you think the industry as a whole and/or employers could do to improve mental health support for employees.",
}

# Conservative PII patterns. The dataset is largely anonymised, so this is a guard.
PII_PATTERNS = {
    "email": re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"),
    "phone": re.compile(r"\b(?:\+?\d[\d\-\s().]{7,}\d)\b"),
    "url": re.compile(r"https?://\S+"),
    # rudimentary capitalised full-name heuristic (First Last), flagged not removed
    "possible_name": re.compile(r"\b[A-Z][a-z]{2,}\s+[A-Z][a-z]{2,}\b"),
}

MIN_CHARS = 40  # drop responses too short to code meaningfully

# Names confirmed by human PII review (advisory heuristic -> confirmed identifier),
# stored only as SHA-256 digests so that the redaction step does not publish the
# identifier it removes. Candidates are the "possible_name" matches; a match is
# replaced with [NAME] when its digest is listed here. Redacted and recorded as an
# action, per the JANUS privacy gate.
CONFIRMED_NAME_SHA256 = {
    "ac489fa5a09de28b0157a302958d8aaf4c68694c0273764d8c4d6207254bd78e",
}


def _sha256(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def redact_confirmed_names(text: str) -> tuple[str, int]:
    """Replace human-confirmed names with [NAME]; return the text and the number
    of distinct confirmed names found in it."""
    found: set[str] = set()

    def _sub(m: re.Match) -> str:
        digest = _sha256(m.group(0))
        if digest in CONFIRMED_NAME_SHA256:
            found.add(digest)
            return "[NAME]"
        return m.group(0)

    return PII_PATTERNS["possible_name"].sub(_sub, text), len(found)


def scan_pii(text: str) -> dict[str, int]:
    hits = {}
    for kind, pat in PII_PATTERNS.items():
        m = pat.findall(text)
        if m:
            hits[kind] = len(m)
    return hits


def redact(text: str) -> str:
    t = PII_PATTERNS["email"].sub("[EMAIL]", text)
    t = PII_PATTERNS["url"].sub("[URL]", t)
    t = PII_PATTERNS["phone"].sub("[PHONE]", t)
    return t


def build(csv_path: str, field_id: str, out_dir: str) -> None:
    if field_id not in FIELDS:
        raise SystemExit(f"unknown field '{field_id}'; choose from {list(FIELDS)}")
    col = FIELDS[field_id]
    df = pd.read_csv(csv_path, dtype=str, keep_default_na=False)
    if col not in df.columns:
        raise SystemExit(f"column not found in CSV: {col!r}")

    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)

    corpus, pii_hits, actions_needed = [], [], 0
    names_redacted = 0
    for i, raw in enumerate(df[col].fillna("")):
        text = raw.strip()
        if len(text) < MIN_CHARS:
            continue
        doc_id = f"2017_{field_id}_{i:04d}"
        hits = scan_pii(text)
        # possible_name is advisory only; email/phone/url trigger redaction
        redactable = {k: v for k, v in hits.items() if k in {"email", "phone", "url"}}
        stored = redact(text) if redactable else text
        stored, n_names = redact_confirmed_names(stored)
        names_redacted += n_names
        if redactable:
            actions_needed += 1
        if hits:
            pii_hits.append({"doc_id": doc_id, "type": ",".join(hits), "count": sum(hits.values())})
        corpus.append({
            "doc_id": doc_id,
            "source": SOURCE,
            "license": LICENSE,
            "consent_status": "public_release_ccbysa",
            "anonymization_notes": "OSMI pre-anonymised; automated PII scan applied at ingest",
            "field_id": field_id,
            "prompt": col,
            "text": stored,
        })

    (out / "corpus.json").write_text(json.dumps(corpus, indent=2, ensure_ascii=False))

    pii_report = {
        "run_id": f"PII_2017_{field_id}",
        "docs_scanned": len(corpus),
        "pii_hits": pii_hits,
        "actions": (
            [f"Redacted email/phone/url tokens in {actions_needed} documents"]
            if actions_needed else
            ["No email/phone/url identifiers detected in selected field"]
        ) + (
            [f"Redacted {names_redacted} human-confirmed name(s) flagged by heuristic"]
            if names_redacted else []
        ) + [f"{len([h for h in pii_hits if 'possible_name' in h['type']])} documents flagged for manual name review (advisory)"],
    }
    (out / "pii_redaction_report.json").write_text(json.dumps(pii_report, indent=2))

    print(f"field: {field_id}")
    print(f"corpus documents (>= {MIN_CHARS} chars): {len(corpus)}")
    print(f"documents with any PII signal: {len(pii_hits)}")
    print(f"documents requiring redaction (email/phone/url): {actions_needed}")
    print(f"written: {out/'corpus.json'} , {out/'pii_redaction_report.json'}")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("csv")
    p.add_argument("--field", default="industry_improvement", choices=list(FIELDS))
    p.add_argument("--out", default="build/osmi2017")
    a = p.parse_args()
    build(a.csv, a.field, a.out)
