"""Reliability and reproducibility measurements (Evaluation section, B.4/B.5).

- inter-coder agreement: Cohen's kappa and Krippendorff's alpha (nominal),
  implemented from scratch to avoid heavy dependencies.
- reproducibility: measures output-hash variance across repeated LLM runs with
  identical parameters, so the paper can report nondeterminism honestly instead
  of asserting bit-reproducibility that commercial APIs do not provide.
"""
from __future__ import annotations

from collections import Counter
from itertools import combinations
from typing import Hashable, Sequence


def cohen_kappa(a: Sequence[Hashable], b: Sequence[Hashable]) -> float:
    if len(a) != len(b):
        raise ValueError("coder label sequences must be equal length")
    n = len(a)
    if n == 0:
        raise ValueError("empty label sequences")
    po = sum(1 for x, y in zip(a, b) if x == y) / n
    ca, cb = Counter(a), Counter(b)
    cats = set(ca) | set(cb)
    pe = sum((ca.get(k, 0) / n) * (cb.get(k, 0) / n) for k in cats)
    if pe == 1.0:
        return 1.0
    return (po - pe) / (1 - pe)


def krippendorff_alpha_nominal(coder_labels: Sequence[Sequence[Hashable]]) -> float:
    """Nominal alpha for >=2 coders, complete data (no missing values).

    coder_labels: one label sequence per coder, all equal length.
    """
    coders = [list(c) for c in coder_labels]
    if len({len(c) for c in coders}) != 1:
        raise ValueError("all coders must label the same number of units")
    units = list(zip(*coders))  # per-unit tuples of labels

    # coincidence matrix over pairable values within units
    coincidence: Counter = Counter()
    total_pairable = 0
    for unit in units:
        m = len(unit)
        if m < 2:
            continue
        for x, y in combinations(unit, 2):
            # unordered pair counted symmetrically, weighted 1/(m-1) per unit
            coincidence[(x, y)] += 1 / (m - 1)
            coincidence[(y, x)] += 1 / (m - 1)
            total_pairable += 2 / (m - 1)

    values = sorted({v for u in units for v in u}, key=str)
    n_v = {v: sum(coincidence[(v, w)] for w in values) for v in values}
    n = sum(n_v.values())
    if n == 0:
        raise ValueError("insufficient pairable data")

    do = sum(coincidence[(v, w)] for v in values for w in values if v != w)
    de = sum(n_v[v] * n_v[w] for v in values for w in values if v != w) / (n - 1)
    if de == 0:
        return 1.0
    return 1 - (do / de)


def reproducibility_report(prompt_logs: Sequence[dict]) -> dict:
    """Group prompt_logs by (input_hash, deterministic params) and report
    whether output_hash is stable within each group."""
    groups: dict[tuple, list[str]] = {}
    for log in prompt_logs:
        key = (
            log.get("input_hash"),
            log.get("llm_model"),
            log.get("temperature"),
            log.get("top_p"),
            log.get("seed"),
        )
        groups.setdefault(key, []).append(log.get("output_hash"))

    rows = []
    for key, outs in groups.items():
        distinct = len(set(outs))
        rows.append(
            {
                "input_hash": key[0],
                "model": key[1],
                "temperature": key[2],
                "seed": key[4],
                "runs": len(outs),
                "distinct_outputs": distinct,
                "bit_reproducible": distinct == 1,
            }
        )
    reproducible = all(r["bit_reproducible"] for r in rows) if rows else None
    return {"groups": rows, "all_bit_reproducible": reproducible}


if __name__ == "__main__":
    # self-tests against known values
    x = ["a", "a", "b", "b", "c"]
    y = ["a", "b", "b", "b", "c"]
    k = cohen_kappa(x, y)
    assert abs(k - 0.6875) < 1e-6, k  # verified by hand
    # perfect agreement
    assert cohen_kappa(x, x) == 1.0
    # alpha: perfect agreement across 2 coders == 1.0
    assert abs(krippendorff_alpha_nominal([x, x]) - 1.0) < 1e-9
    print("metrics self-tests passed; kappa(example)=", round(k, 3))
