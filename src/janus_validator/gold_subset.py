"""Select a stratified, seeded gold subset for human coding.

The human-coded gold set is the reference against which the LLM-assisted pass is
measured for inter-coder agreement. Sampling is stratified by response length
(tertiles) so short and long narratives are both represented, and seeded so the
subset is reproducible and reportable.

Outputs a blank coding template (human_codes left empty) for the human coder to
fill, plus a manifest recording the sampling parameters.
"""
from __future__ import annotations

import argparse
import json
import random
from pathlib import Path


def select(corpus_path, out_dir, n=50, seed=17):
    corpus = json.loads(Path(corpus_path).read_text())
    ranked = sorted(corpus, key=lambda d: len(d["text"]))
    third = max(1, len(ranked) // 3)
    strata = {"short": ranked[:third], "mid": ranked[third:2 * third], "long": ranked[2 * third:]}

    rng = random.Random(seed)
    per = n // 3
    picked = []
    for name, docs in strata.items():
        k = min(per, len(docs))
        picked += rng.sample(docs, k)
    # top up to n if integer division left a remainder
    remaining = [d for d in corpus if d not in picked]
    while len(picked) < min(n, len(corpus)):
        picked.append(rng.choice(remaining))
        remaining.remove(picked[-1])

    template = [{
        "doc_id": d["doc_id"], "prompt": d["prompt"], "text": d["text"],
        "human_codes": [], "note": "",
    } for d in sorted(picked, key=lambda x: x["doc_id"])]

    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "gold_template.json").write_text(json.dumps(template, indent=2, ensure_ascii=False))
    (out / "gold_manifest.json").write_text(json.dumps(
        {"source_corpus": str(corpus_path), "n_requested": n, "n_selected": len(template),
         "seed": seed, "stratification": "text-length tertiles"}, indent=2))

    print(f"gold subset: {len(template)} documents (seed={seed}, stratified by length)")
    print(f"fill 'human_codes' in {out/'gold_template.json'}, then run IAA against the LLM pass")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("corpus")
    p.add_argument("--n", type=int, default=50)
    p.add_argument("--seed", type=int, default=17)
    p.add_argument("--out", default="build/gold")
    a = p.parse_args()
    select(a.corpus, a.out, a.n, a.seed)
