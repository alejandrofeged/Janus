"""Orchestration: load a JANUS artefact bundle, run every gate, and emit an
export decision. ALLOW iff all gates pass. This is the enforceable core.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .gates import ALL_GATES, GateResult

# file -> bundle key mapping used when loading a directory of artefacts
FILE_MAP = {
    "codebook": "codebook",
    "coded_segments": "coded_segments",
    "themes": "themes",
    "archetypes": "archetypes",
    "review_report": "review_reports",
    "review_reports": "review_reports",
    "reference_report": "reference_report",
    "pii_redaction_report": "pii_redaction_report",
    "prompt_logs": "prompt_logs",
    "ai_use_disclosure": "ai_use_disclosure",
}


@dataclass
class ExportDecision:
    allowed: bool
    results: list[GateResult]

    def report(self) -> str:
        head = "EXPORT: ALLOWED" if self.allowed else "EXPORT: BLOCKED"
        lines = [head, "=" * len(head)]
        lines += [str(r) for r in self.results]
        n_fail = sum(1 for r in self.results if not r.passed)
        lines.append("")
        lines.append(f"{len(self.results) - n_fail}/{len(self.results)} gates passed")
        return "\n".join(lines)


def load_bundle(path: str | Path) -> dict[str, Any]:
    """Load a directory of *.json artefacts into a single bundle dict.
    Filenames are matched by stem (version suffixes like _v1 are stripped)."""
    path = Path(path)
    bundle: dict[str, Any] = {}
    for f in sorted(path.glob("*.json")):
        stem = f.stem
        for suffix in ("_v1", "_v2", "_v3"):
            if stem.endswith(suffix):
                stem = stem[: -len(suffix)]
        key = FILE_MAP.get(stem)
        if key is None:
            continue
        data = json.loads(f.read_text())
        # artefacts that the bundle treats as collections
        if key in {"coded_segments", "themes", "archetypes", "review_reports", "prompt_logs"}:
            data = data if isinstance(data, list) else [data]
        bundle[key] = data
    # optional plain-text disclosure
    disc = path / "ai_use_disclosure.txt"
    if disc.exists():
        bundle["ai_use_disclosure"] = disc.read_text().strip()
    return bundle


def validate(bundle: dict[str, Any]) -> ExportDecision:
    results = [gate(bundle) for gate in ALL_GATES]
    allowed = all(r.passed for r in results)
    return ExportDecision(allowed=allowed, results=results)
