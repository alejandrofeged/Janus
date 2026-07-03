"""Code the Dunivin passages with a current model, replicating the paper's
best-performing configuration: per-code prompts with chain-of-thought
justification, temperature 0, modal vote over N repeated runs. Output is written
in the processed_responses.csv format the benchmark scorer consumes, so a current
model can be placed head to head with the paper's GPT-4/GPT-3.5 numbers on the
same held-out test passages (ids 9-119).

Requires ANTHROPIC_API_KEY. Run locally.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import urllib.request
from collections import Counter
from importlib import resources
from pathlib import Path

import pandas as pd

PREFACE = (
    "You are applying qualitative codes to articles, book reviews, and opinion pieces "
    "referencing W.E.B. Du Bois, to track how he is represented in news media over time. "
    "Below is one code and how to apply it.\n\n"
)
INSTRUCTION = (
    "\nI will give you a passage. First reason briefly about whether the code applies, "
    "then end with a final line exactly of the form:\nCodes applied: <CODE NAME or none>\n"
)


def _defs() -> dict:
    with resources.files("janus_validator").joinpath("codebook_dunivin.json").open() as f:
        return json.load(f)


def _call(system: str, user: str, model: str, temperature: float) -> str:
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        raise RuntimeError("ANTHROPIC_API_KEY not set")
    body = json.dumps({
        "model": model, "max_tokens": 600, "temperature": temperature,
        "system": system, "messages": [{"role": "user", "content": user}],
    }).encode()
    req = urllib.request.Request(
        "https://api.anthropic.com/v1/messages", data=body,
        headers={"content-type": "application/json", "x-api-key": key,
                 "anthropic-version": "2023-06-01"})
    with urllib.request.urlopen(req, timeout=120) as r:
        data = json.loads(r.read())
    return "".join(b.get("text", "") for b in data.get("content", []) if b.get("type") == "text")


def _applied(reply: str, code: str) -> int:
    low = reply.lower()
    idx = low.rfind("codes applied")
    tail = low[idx:] if idx != -1 else low
    return 1 if re.search(re.escape(code.lower()), tail) else 0


def run(passages_csv, out_dir, model, temperature=0.0, runs=7, test_ids=range(9, 120)):
    defs = _defs()
    passages = pd.read_csv(passages_csv)
    idcol = "id" if "id" in passages.columns else passages.columns[0]
    if idcol != "id":
        passages = passages.rename(columns={idcol: "id"})
    if "id" not in passages.columns:
        passages["id"] = passages.index
    sub = passages[passages["id"].isin(set(test_ids))]

    rows = []
    for _, p in sub.iterrows():
        rec = {"id": int(p["id"]), "passage": p["passage"]}
        for code, definition in defs.items():
            system = PREFACE + f"Title: {code}\nDefinition: {definition}\n" + INSTRUCTION
            votes = []
            for _ in range(runs):
                reply = _call(system, f'Passage:\n"""{p["passage"]}"""', model, temperature)
                votes.append(_applied(reply, code))
            rec[code] = Counter(votes).most_common(1)[0][0]  # modal vote
        rows.append(rec)
        print(f"coded id={rec['id']}")

    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    df = pd.DataFrame(rows)
    df.to_csv(out / "processed_responses.csv", index=False)
    print(f"wrote {out/'processed_responses.csv'} ({len(df)} passages, model={model}, runs={runs})")


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("passages_csv")
    a.add_argument("--model", default="claude-sonnet-4-6")
    a.add_argument("--runs", type=int, default=7)
    a.add_argument("--temperature", type=float, default=0.0)
    a.add_argument("--out", default="output/current-model")
    args = a.parse_args()
    run(args.passages_csv, args.out, args.model, args.temperature, args.runs)
