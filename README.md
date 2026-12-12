<p align="center"><img src="assets/banner.svg" alt="JANUS: enforceable, auditable LLM-assisted research" width="100%"></p>

<p align="center">
<a href="paper/janus_peerj.pdf"><img src="https://img.shields.io/badge/status-manuscript-000000?style=flat-square" alt="status: manuscript"></a>
<a href="https://doi.org/10.5281/zenodo.21170613"><img src="https://img.shields.io/badge/DOI-10.5281%2Fzenodo.21170613-000000?style=flat-square" alt="Zenodo DOI 10.5281/zenodo.21170613"></a>
<a href="https://doi.org/10.21203/rs.3.rs-7580516/v1"><img src="https://img.shields.io/badge/preprint-10.21203%2Frs.3.rs--7580516%2Fv1-000000?style=flat-square" alt="Research Square preprint 10.21203/rs.3.rs-7580516/v1"></a>
<a href="LICENSE"><img src="https://img.shields.io/badge/license-CC%20BY%204.0-000000?style=flat-square" alt="license: CC BY 4.0"></a>
<img src="https://img.shields.io/badge/python-3.10%2B-000000?style=flat-square" alt="python 3.10+">
</p>

JANUS is a protocol for using large language models (LLMs) in qualitative research without losing the audit trail, and this repository turns that protocol into code. A validator reads a bundle of analysis artefacts, runs eight checks, and allows export only when all eight pass; otherwise the command exits non-zero, so the same rules can block a continuous-integration pipeline. The contribution is the enforceable audit layer around coding, not the accuracy of LLM coding itself, which prior work established and which is reproduced here rather than claimed.

**Paper.** [`paper/janus_peerj.pdf`](paper/janus_peerj.pdf), *JANUS: An Enforceable, Auditable Reference Implementation for Large Language Model-Assisted Qualitative Analysis*, with its LaTeX source in [`paper/`](paper/). It supersedes the 2025 conceptual preprint on Research Square ([10.21203/rs.3.rs-7580516/v1](https://doi.org/10.21203/rs.3.rs-7580516/v1)). The Python package is `janus-validator`; its command is `janus-validate`.

## Highlights

<table>
<tr>
<td align="center" width="25%"><h3>8 / 8</h3><sub>seeded defects blocked with the gates on; 0 / 8 with the gates off</sub></td>
<td align="center" width="25%"><h3>4 of 8</h3><sub>checks failed on the framework's own worked example</sub></td>
<td align="center" width="25%"><h3>κ = 0.68</h3><sub>GPT-4 vs a human gold standard, 111 held-out passages (reproduced, not new)</sub></td>
<td align="center" width="25%"><h3>1 of 9</h3><sub>privacy flags in 397 "anonymised" survey responses that was a real name</sub></td>
</tr>
</table>

- **The framework failed its own check first.** The worked-example bundle in `examples/as_published` had no character offsets and no privacy, reference or disclosure artefacts, so export was blocked. The corrected bundle in `examples/corrected` passes all eight checks.
- **Anonymised text still held identifiers.** The privacy scan flagged 9 of 397 OSMI survey responses. Eight were false positives ("Silicon Valley", "Mental Health"); one was a genuine personal name, confirmed and redacted. A further response disclosed a diagnosis together with a named healthcare provider.
- **One undocumented choice changed a conclusion.** Scoring the full Dunivin corpus instead of the held-out test split shifted reliability enough to change the qualitative result, including whether chain-of-thought prompting helped at all. Recording that kind of choice is what JANUS is for.
- **8 / 8 tests the wiring, not the detection rate.** Each seeded defect was built to hit one gate, so a perfect score is expected by construction. The blinded study that would make it evidence is specified in `seeded_errors/protocol.md` and has not been run.

## The export decision

```text
artefact bundle (a directory of *.json files plus ai_use_disclosure.txt)
        |
        v
janus-validate <dir>
        |   schema_conformance   privacy       coding        traceability
        |   claim_evidence_contract   adversarial   reference   disclosure
        |
        +-- all 8 pass --> EXPORT: ALLOWED   exit 0
        +-- any fails ---> EXPORT: BLOCKED   exit 1, findings listed per check
```

## What is here

| Path | Contents |
|---|---|
| `src/janus_validator/` | The package. `validator.py` loads a bundle and returns the export decision; `gates.py` holds the eight checks; `schemas.py` the normative JSON Schemas; `cli.py` the `janus-validate` command. Pipelines: `osmi_ingest.py` (ingestion and PII scan), `gold_subset.py` (stratified, seeded sampling), `coding.py` (first-pass LLM coding, with a mock engine for plumbing tests). Metrics: `metrics.py` (Cohen's kappa, Krippendorff's alpha, reproducibility report), `iaa.py` (inter-coder agreement). Benchmark: `dunivin_code.py`, `dunivin_benchmark.py`, `codebook_dunivin.json`. |
| `examples/as_published/` | The worked-example bundle as first assembled from the framework's artefact conventions. Export blocked, 4 of 8 checks failed. |
| `examples/as_published_validation_report.txt` | The validator's report on that bundle. |
| `examples/corrected/` | The corrected bundle: offsets supplied, privacy, reference and disclosure artefacts generated. Export allowed, 8 of 8. Also the seed bundle for the ablation. |
| `build/osmi2017_industry/` | Ingested OSMI corpus for the question on what the industry and employers could do (397 documents), its PII report, and the 50-document gold subset in `gold/`. |
| `build/osmi2017_employer/` | Ingested OSMI corpus and PII report for the question on conversations with an employer (167 documents). |
| `build/coding_gold_llm/` | First-pass LLM coding of the 50-document subset: codebook (19 codes) and coded segments. |
| `build/coding_gold_human/` | Blank template for the second, human coding. |
| `build/dunivin_benchmark/` | Reliability reproduction report and the six-configuration sweep. |
| `build/_mock_plumbing/` | Output of the deterministic mock coder. Plumbing test only; it is not data. |
| `seeded_errors/` | `inject.py` (eight defect injectors, gates on vs gates off) and `protocol.md` (design of the blinded study). |
| `tests/` | Gate, metric and seeded-error tests. |
| `paper/` | `janus_peerj.tex`, `.pdf`, `.bbl` (current manuscript; PeerJ class `wlpeerj.cls`; bibliography `sample.bib`) and `janus_method_paper_v1.tex`, `.pdf` (an earlier draft of the same paper in plain article format). |
| `RESULTS.md` | The results section, with every number. |
| `run_local.sh`, `run_benchmark_local.sh` | API-backed runs (see Quick start). |
| `pyproject.toml`, `CITATION.cff`, `RELEASE_CHECKLIST.md`, `LICENSE` | Package metadata, citation metadata, Zenodo archiving steps, licence. |

### Datasets

- **OSMI Mental Health in Tech Survey (2017).** Open-text responses released by Open Sourcing Mental Illness under CC BY-SA 4.0 (https://osmihelp.org/research/index.html). The raw CSV is not included. After ingestion, the field asking what the industry and employers could do to improve mental health support yields 397 responses of at least 40 characters. A subset of 50, stratified by length tertiles and seeded (seed 17), is drawn for first-pass coding. The licence is share-alike, and that carries over to the derived corpora in `build/osmi2017_*`.
- **Socio-historical coding gold standard (Dunivin, 2025).** A human gold standard of paragraph-length passages with nine binary codes: 233 passages, of which a held-out test set of 111 (passage ids 9 to 119) is used for reliability, matching the original study. It is released by its authors and not redistributed here. To rerun the benchmark, place `gold_standard_coding.csv` and `passages.csv` from the original OSF release in `./dunivin/`. Citation: Dunivin, Z. O. (2025). Scaling hermeneutics: a guide to qualitative coding with LLMs. *EPJ Data Science*.

## Quick start

### Requirements

- **Python** 3.10 or later (`pyproject.toml`); developed with 3.12.
- **Operating system:** developed and tested on Linux (Ubuntu 24.04). No OS-specific code, no GPU.
- **Dependencies:** `jsonschema>=4.0` is declared. `pandas` is used by ingestion, the Dunivin benchmark and one test, but is not yet declared in `pyproject.toml`, so install it separately. `pytest>=7` comes with the `dev` extra. Versions are lower bounds, not pins.
- **Network and API:** needed only to regenerate model coding, through the Anthropic Messages API (`ANTHROPIC_API_KEY`; default model string `claude-sonnet-4-6`, changed with `--model` or the scripts' first argument). Validation, gates, metrics, the ablation and the tests run offline. The GPT-4 and GPT-3.5 figures were obtained by rescoring the model outputs released with the original study; this repository contains no OpenAI client.

### Without an API key

```bash
pip install -e ".[dev]"
pip install pandas

# Validate a bundle. Exit code 0 = export allowed, 1 = export blocked.
janus-validate examples/as_published   # EXPORT: BLOCKED, 4/8 gates passed
janus-validate examples/corrected      # EXPORT: ALLOWED, 8/8 gates passed

# Seeded-error ablation, gates on vs gates off (defaults to examples/corrected)
python seeded_errors/inject.py

# Tests
pytest -q
```

### With an API key

The two scripts are not marked executable in the repository, so call them through `bash`.

```bash
export ANTHROPIC_API_KEY=...

# First-pass coding of the OSMI corpus, then a reproducibility probe
# (a 20-document slice coded three times with identical parameters)
bash run_local.sh [model]

# Code the Dunivin test passages with a current model (modal vote over N runs)
# and score it against the human gold. Needs the OSF files in ./dunivin/
bash run_benchmark_local.sh [model] [runs]     # default: 7 runs
```

### Pipeline modules

```bash
# Ingest one OSMI free-text field and run the PII scan
python -m janus_validator.osmi_ingest <osmi_2017.csv> --field industry_improvement --out build/osmi2017_industry

# Draw the stratified, seeded gold subset
python -m janus_validator.gold_subset build/osmi2017_industry/corpus.json --n 50 --seed 17 --out build/osmi2017_industry/gold

# First-pass coding: --engine api (needs a key) or --engine mock (plumbing only; output is not data)
python -m janus_validator.coding build/osmi2017_industry/corpus.json --engine mock --limit 5 --out build/mock_check

# Agreement between a human and an LLM coding of the same documents
python -m janus_validator.iaa <human_segments.json> <llm_segments.json> <codebook.json>

# Rescore released model outputs against the gold
# (<outputs_dir> holds one sub-folder per configuration, each with a processed_responses.csv)
python -m janus_validator.dunivin_benchmark dunivin/gold_standard_coding.csv <outputs_dir>
```

## How it works

### Stages

JANUS rests on three pillars (rigour, reproducibility, responsibility) and runs through gated stages. Each stage has an owner, defined inputs and outputs, and a gate that must pass before the next one starts.

1. **Input preparation.** Documents get identifier, source, licence, consent and anonymisation metadata, and pass a PII scan. A redaction report is required before coding.
2. **First-pass coding.** An LLM codes under a fixed schema. Each quote must be an exact substring of the source; character offsets are recovered by locating the quote in the text, not taken from the model. Humans then review, refine and merge codes.
3. **Theme and archetype synthesis.** Every theme and archetype links to supporting segment identifiers, not to free text.
4. **Adversarial review.** Structured error hunting by at least two humans of mixed expertise, with issues logged by severity and status.
5. **Manuscript production.** The model helps with structure and clarity, never with evidence or results. Export needs a complete reference report and an AI-use disclosure.
6. **Provenance packaging.** Artefacts are wrapped as FAIR digital objects, with nanopublications where appropriate. Specified, not yet implemented in this repository (see Status and limitations).

### The eight checks

Two binding rules give the framework its character. The claim-evidence contract requires every assertion in a theme, archetype or manuscript to link to an evidence span or a verified reference. Traceability requires archetypes to resolve through themes and codes to segments. The paper names six quality gates; the validator runs them together with schema conformance and the claim-evidence contract, eight checks in all (`ALL_GATES` in `gates.py`).

| Check | Blocks export when |
|---|---|
| `schema_conformance` | any artefact violates its JSON Schema in `schemas.py` |
| `privacy` | the PII redaction report is missing or records no actions |
| `coding` | the codebook or the coded segments are missing, or human or hybrid validation covers less than 80% of segments |
| `traceability` | a segment or theme uses a code that is not in the codebook, a theme claims a segment that carries none of its codes, or archetype evidence is not a coded segment (codes referenced by label instead of identifier raise a warning only) |
| `claim_evidence_contract` | a theme or archetype has no supporting evidence, or cites a segment or reference that does not resolve |
| `adversarial` | a review issue of high or critical severity is still open |
| `reference` | the reference report is missing or not `complete`, or holds a citation that was not found and was not replaced or removed |
| `disclosure` | the AI-use disclosure is absent or empty |

### Reliability benchmark

Each of the nine Dunivin codes is treated as a binary judgment per passage, and Cohen's kappa is computed against the human gold on the 111 held-out passages. Kappa and Krippendorff's alpha are implemented from scratch in `metrics.py` and tested against a hand-computed value.

| Configuration | Mean κ | Codes with κ ≥ 0.79 | Codes with κ ≥ 0.60 |
|---|---|---|---|
| GPT-4, per code, with justification | 0.676 | 2 | 7 |
| GPT-4, full codebook, with justification | 0.596 | 1 | 4 |
| GPT-4, per code, without justification | 0.592 | 1 | 6 |
| GPT-4, full codebook, without justification | 0.465 | 0 | 3 |
| GPT-3.5, per code, with justification | 0.338 | 0 | 0 |
| GPT-3.5, per code, without justification | 0.291 | 0 | 0 |

Source: `build/dunivin_benchmark/sweep_results.csv`. Two codes sit on the thresholds (Collective Synecdoche 0.788, Coalition Building 0.597), which the original study counts as three codes at 0.79 and eight at 0.60. GPT-3.5 at 0.34 matches the published value, which also checks the kappa code against an external result.

### Seeded-error ablation

Starting from the export-ready `examples/corrected` bundle, `inject.py` injects one defect at a time: a fabricated citation, a theme citing a non-existent segment, an archetype without evidence, an omitted privacy action, an open critical review issue, a schema violation, an orphaned code and a removed disclosure. Each corrupted bundle runs twice, once through the validator and once through a permissive baseline that exports anything well-formed. A defect counts as caught when export flips to blocked. The harness works on fixed bundles, so its results are deterministic.

## Status and limitations

- **Status.** Manuscript, not yet published in a journal. Package version 0.1.0, archived on Zenodo as release v0.1.01.
- **The ablation shows a mechanism, not a detection rate.** The blinded study (subtle defects the gates are not expected to catch, clean decoys to measure the false-block rate, a human baseline where available, McNemar's test on the paired outcomes) is specified in `seeded_errors/protocol.md` and has not been run.
- **The reliability figure is borrowed.** It reproduces a published result from a gold standard built by a small number of coders in one domain. It tests the method, not any substantive claim about that domain.
- **The coding demonstration is small.** One corpus, a 50-document subset. Nineteen codes were induced across fifty short responses, several used only once: the over-generation that human consolidation exists to correct. Inter-coder agreement on this corpus waits for a second human coder and is not reported.
- **Provenance of the first-pass coding.** The coding in `build/coding_gold_llm/` was produced with Claude in a chat session, as the `provenance` field of its codebook records, not through `coding.py`, so it has no prompt logs.
- **Adversarial review was lighter than specified.** It did not always involve two independent human reviewers.
- **The FAIR layer is partly narrative.** A validated research-object crate (RO-Crate) and a resolvable nanopublication for a complete analysis remain to be produced.
- **Reproducibility is claimed for the audit trail, not for generation.** Commercial models are not bit-reproducible, even at temperature 0 with a fixed seed. Gate decisions and the audit trail are deterministic; generation variance is measured (`reproducibility_report` in `metrics.py`), not assumed away.
- **Packaging gaps.** `pandas` is not yet declared in `pyproject.toml`, and the two shell scripts are not marked executable.

## JANUS in operation

The same contract governs a non-qualitative setting: public situation reports from an operational wildfire and flood early warning model. Every figure traces to a model run and its configuration, every report ends with binding falsifiable tests, and the scoring, retractions and corrections are published. See [capybara-ews](https://github.com/alejandrofeged/capybara-ews).

The validator does not yet run over those reports. Structuring their claims so that a recommendation without an evidence link is blocked, as an unsupported theme is blocked here, is the next step named in the paper. The deployment itself is treated in a companion paper, which is not in this repository.

## Lineage

- **From preprint to implementation.** The framework was first described in a conceptual preprint (Research Square, 2025, [10.21203/rs.3.rs-7580516/v1](https://doi.org/10.21203/rs.3.rs-7580516/v1)). This repository is the enforceable reference implementation that followed, and the manuscript in `paper/` supersedes the preprint.
- **FAIR2Adapt.** JANUS's provenance packaging (FAIR digital objects, RO-Crate, nanopublications) is inspired by the [FAIR2Adapt](https://fair2adapt-eosc.eu) project, FAIR-by-design data and tools for climate change adaptation (code at [github.com/FAIR2Adapt](https://github.com/FAIR2Adapt)). Alejandro Feged-Rivadeneira contributed the project deliverable *D6.1 Stocktaking report on adaptation data and knowledge needs* (Zenodo, [10.5281/zenodo.18017945](https://doi.org/10.5281/zenodo.18017945)). In this release that packaging is specified, not yet implemented.

## Citation

If you use this software or data, please cite the paper and the archived release:

- Feged-Rivadeneira, A. *JANUS: An Enforceable, Auditable Reference Implementation for Large Language Model-Assisted Qualitative Analysis.* Manuscript.
- Archived release: Zenodo, DOI [10.5281/zenodo.21170613](https://doi.org/10.5281/zenodo.21170613).
- Earlier framework preprint: Research Square, DOI [10.21203/rs.3.rs-7580516/v1](https://doi.org/10.21203/rs.3.rs-7580516/v1).

A machine-readable citation is in [`CITATION.cff`](CITATION.cff).

## License and contributing

- **License.** The repository is released under CC BY 4.0 ([`LICENSE`](LICENSE); `pyproject.toml` and `CITATION.cff` say the same). Third-party corpora keep their own licences: OSMI under CC BY-SA 4.0, which also covers the derived corpora in `build/osmi2017_*`; the Dunivin gold standard under the terms of its original release (not redistributed here).
- **Contributing.** Issues and pull requests are welcome. Run `pytest -q` before submitting, keep changes covered by tests, and ship any new artefact type with its JSON Schema and a gate test, so the claim-evidence contract stays enforceable.

<p><img src="https://raw.githubusercontent.com/alejandrofeged/alejandrofeged/main/assets/remolinos-banda.jpg" alt="" width="100%"></p>
<p align="center">Part of <a href="https://github.com/alejandrofeged">github.com/alejandrofeged</a> · <a href="https://alejandrofeged.netlify.app/">alejandrofeged.netlify.app</a></p>
