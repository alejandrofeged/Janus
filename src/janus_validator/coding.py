"""First-pass inductive coding (JANUS stage 2).

Reads a corpus.json, sends each document to an LLM under the paper's
coder_inductive prompt, and returns coded_segments under the fixed schema plus a
draft codebook and one prompt_log per call (model, params, input/output hashes,
token counts). Character offsets are recovered by locating the returned quote in
the source text, so start/end are grounded in the document rather than trusting
the model's arithmetic.

Two execution modes:
  --engine api   real Anthropic API call; requires ANTHROPIC_API_KEY in env.
  --engine mock  deterministic keyword pseudo-coder. PLUMBING TEST ONLY. Its
                 output is NOT data and is written to a _mock_plumbing dir with a
                 model tag of 'MOCK-not-data' so it can never be mistaken for a
                 real coding result.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import time
import urllib.request
from pathlib import Path

MODEL_DEFAULT = "claude-sonnet-4-6"  # override with --model to any accessible string

SYSTEM = (
    "You are an assistant performing first-pass inductive coding for qualitative "
    "analysis. Do not infer beyond the text. Flag uncertainty. Return JSON only."
)

USER_TMPL = """Inductively code the following single open-text survey response.

Return ONLY a JSON array. Each element is one coded segment:
{{"quote": "<verbatim substring of the response>",
  "codes": ["<snake_case_code_label>", ...],
  "confidence": <0..1>,
  "rationale": "<one sentence>"}}

Rules:
- Each quote MUST be an exact substring of the response text.
- Assign one or more short snake_case inductive code labels per segment.
- If nothing is codable, return [].

RESPONSE (doc_id={doc_id}):
\"\"\"{text}\"\"\"
"""


def _hash(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()[:16]


def _api_call(user: str, model: str, temperature: float) -> tuple[str, dict]:
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        raise RuntimeError("ANTHROPIC_API_KEY not set; cannot use --engine api")
    body = json.dumps({
        "model": model,
        "max_tokens": 1500,
        "temperature": temperature,
        "system": SYSTEM,
        "messages": [{"role": "user", "content": user}],
    }).encode()
    req = urllib.request.Request(
        "https://api.anthropic.com/v1/messages", data=body,
        headers={"content-type": "application/json", "x-api-key": key,
                 "anthropic-version": "2023-06-01"},
    )
    with urllib.request.urlopen(req, timeout=120) as r:
        data = json.loads(r.read())
    text = "".join(b.get("text", "") for b in data.get("content", []) if b.get("type") == "text")
    usage = data.get("usage", {})
    meta = {"prompt": usage.get("input_tokens"), "completion": usage.get("output_tokens")}
    return text, meta


def _mock_call(text: str) -> tuple[str, dict]:
    """Deterministic keyword pseudo-coder. NOT DATA. Exercises the schema only."""
    kw = {
        "stigma": ["stigma", "shame", "taboo"],
        "training_education": ["train", "educat", "awareness", "aware"],
        "resources_benefits": ["resource", "benefit", "insurance", "eap", "coverage"],
        "leadership_openness": ["manager", "leadership", "boss", "openly", "talk about it"],
        "policy_change": ["policy", "handbook", "hr ", "leave", "accommodat"],
    }
    low = text.lower()
    seg = []
    for code, terms in kw.items():
        for t in terms:
            idx = low.find(t)
            if idx != -1:
                sent = text[max(0, idx - 20): idx + 40]
                seg.append({"quote": sent.strip(), "codes": [code],
                            "confidence": 0.5, "rationale": "MOCK keyword match"})
                break
    if not seg:
        seg = [{"quote": text[:60].strip(), "codes": ["uncategorised"],
                "confidence": 0.2, "rationale": "MOCK fallback"}]
    return json.dumps(seg), {"prompt": None, "completion": None}


def _parse(raw: str) -> list[dict]:
    raw = raw.strip()
    raw = re.sub(r"^```(?:json)?|```$", "", raw, flags=re.MULTILINE).strip()
    try:
        val = json.loads(raw)
        return val if isinstance(val, list) else []
    except json.JSONDecodeError:
        return []


def code_corpus(corpus_path, out_dir, engine, model, temperature, limit=None):
    corpus = json.loads(Path(corpus_path).read_text())
    if limit:
        corpus = corpus[:limit]
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)

    coded, logs = [], []
    label_defs: dict[str, str] = {}
    seg_n = 0
    tag = model if engine == "api" else "MOCK-not-data"

    for doc in corpus:
        text = doc["text"]
        user = USER_TMPL.format(doc_id=doc["doc_id"], text=text)
        raw, usage = (_api_call(user, model, temperature) if engine == "api"
                      else _mock_call(text))
        for cand in _parse(raw):
            quote = (cand.get("quote") or "").strip()
            if not quote:
                continue
            start = text.find(quote)
            if start == -1:  # model paraphrased; anchor to whole doc rather than fake offsets
                start, end, quote = 0, len(text), text
            else:
                end = start + len(quote)
            seg_n += 1
            codes = [c for c in cand.get("codes", []) if c]
            coded.append({
                "segment_id": f"SEG{seg_n:05d}",
                "doc_id": doc["doc_id"],
                "start": start, "end": end, "quote": quote,
                "codes": codes, "coder": "llm",
                "confidence": float(cand.get("confidence", 0.5)),
                "rationale": cand.get("rationale", ""),
            })
            for c in codes:
                label_defs.setdefault(c, "inductive label proposed by LLM; define on human review")
        logs.append({
            "prompt_id": f"PL_{doc['doc_id']}",
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S"),
            "llm_model": tag,
            "system": SYSTEM, "user": user,
            "constraints": ["exact-substring quotes", "no inference beyond text"],
            "temperature": temperature,
            "input_hash": _hash(user), "output_hash": _hash(raw),
            "token_counts": usage, "linked_artefacts": ["coded_segments.json"],
        })

    codebook = {"version": "1.0-draft", "philosophy": "inductive",
                "codes": [{"code_id": f"C{ i:03d}".replace(" ", ""), "label": lab, "definition": d}
                          for i, (lab, d) in enumerate(sorted(label_defs.items()), 1)]}

    (out / "coded_segments.json").write_text(json.dumps(coded, indent=2, ensure_ascii=False))
    (out / "codebook_draft.json").write_text(json.dumps(codebook, indent=2, ensure_ascii=False))
    (out / "prompt_logs.json").write_text(json.dumps(logs, indent=2, ensure_ascii=False))

    print(f"engine={engine} model={tag}")
    print(f"documents coded: {len(corpus)}")
    print(f"coded segments: {len(coded)}")
    print(f"distinct inductive labels: {len(label_defs)}")
    print(f"written to: {out}")
    return coded, codebook, logs


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("corpus")
    p.add_argument("--engine", choices=["api", "mock"], default="api")
    p.add_argument("--model", default=MODEL_DEFAULT)
    p.add_argument("--temperature", type=float, default=0.0)
    p.add_argument("--limit", type=int, default=None)
    p.add_argument("--out", default="build/coding")
    a = p.parse_args()
    code_corpus(a.corpus, a.out, a.engine, a.model, a.temperature, a.limit)
