# JANUS: an enforceable, auditable reference implementation for LLM-assisted qualitative analysis

**Paper.** The current manuscript is [`paper/janus_peerj.pdf`](paper/janus_peerj.pdf), with its LaTeX source in [`paper/`](paper/). It supersedes the earlier conceptual preprint on Research Square ([10.21203/rs.3.rs-7580516/v1](https://doi.org/10.21203/rs.3.rs-7580516/v1)).

## Title
**janus-validator** — the reference implementation, schemas, pipelines, and evaluation harness for the JANUS framework for auditable, large-language-model (LLM)-assisted qualitative analysis and manuscript production.

## Description
JANUS turns a set of quality gates and a claim–evidence contract into executable code. The core is a **validator** that ingests a bundle of analysis artefacts (codebooks, coded segments, themes, archetypes, review reports, reference reports, AI-use disclosures, provenance), checks each against a normative JSON schema, evaluates the gates and the claim–evidence and traceability contracts, and returns a **single export decision** that is permitted only when every gate passes. The command-line entry point exits with a non-zero status when export is blocked, so the contract can run unchanged in continuous integration. The repository also contains the ingestion and coding pipelines, the reliability-benchmark harness, and the seeded-error ablation used in the accompanying paper.

This repository accompanies the paper *JANUS: An Enforceable, Auditable Reference Implementation for Large Language Model–Assisted Qualitative Analysis*. An earlier conceptual version of the framework was released as a preprint (Research Square, DOI 10.21203/rs.3.rs-7580516/v1).

## Dataset information
Two corpora are used; both, with all derived artefacts, are released with the implementation under `examples/`.

- **OSMI Mental Health in Tech Survey (2017).** Open-text responses released by Open Sourcing Mental Illness under CC BY-SA 4.0 (https://osmihelp.org/research/index.html). After ingestion, the target open-text field yields 397 responses of at least 40 characters, from which a stratified, seeded subset of 50 is drawn for first-pass coding.
- **Socio-historical coding gold standard (Dunivin, 2025).** A previously released human gold standard of paragraph-length passages with nine binary codes (233 passages; a held-out test set of 111 is used for reliability estimation), released by its original authors. See the paper's References for the citation and the source release for the dataset DOI.

## Code information
- `src/` — the validator, JSON schemas, ingestion pipeline, coding pipeline, agreement/reliability code, and packaging utilities.
- `examples/` — worked-example bundles (a conformant bundle and a deliberately non-conformant one) plus the released corpora and derived artefacts.
- `seeded_errors/` — the seeded-error ablation: an export-ready bundle and the defect injectors.
- `tests/` — unit and integration tests, including gate-decision tests.
- `paper/` — the LaTeX manuscript (`janus_peerj.tex`, `sample.bib`), the companion paper, and Supplementary Material S1 (the FAIR public-policy FDO bundle).
- `run_local.sh`, `run_benchmark_local.sh` — convenience entry points.
- `pyproject.toml` — package metadata and pinned dependencies.
- `.zenodo.json`, `CITATION.cff` — archival and citation metadata.

## Usage instructions
```bash
# 1. Install (editable) into a Python 3.12 environment
pip install -e .

# 2. Validate a bundle: exits non-zero if export is blocked
janus-validate examples/bundle_conformant
janus-validate examples/bundle_nonconformant   # expect a blocked decision

# 3. Reproduce the reliability benchmark against the human gold standard
./run_benchmark_local.sh

# 4. Run the seeded-error ablation (gates enabled vs disabled)
./run_local.sh seeded_errors

# 5. Run the tests
pytest -q
```
The language-model calls require an API key in the environment (`OPENAI_API_KEY`); the audit layer, gates, and metrics run locally and need no key.

## Requirements
- **Python** 3.12
- **Operating system:** developed and tested on Linux (Ubuntu 24.04); OS-independent, no GPU required.
- **Python dependencies:** pinned in `pyproject.toml` (JSON-schema validation, data handling, and agreement-metric libraries). Install via `pip install -e .`.
- **Network/API:** access to the OpenAI API (`gpt-4`, `gpt-3.5-turbo`) is needed only to regenerate model coding; all validation and metric steps run offline.

## Methodology
The pipeline proceeds through gated stages: input preparation and a privacy gate; first-pass LLM coding with human validation; archetype and metaphor synthesis with mandatory segment-level evidence links; adversarial review; manuscript production with a reference report and AI-use disclosure; and provenance packaging as FAIR digital objects. Reliability is measured with chance-corrected agreement (Cohen's kappa, with Krippendorff's alpha as a cross-check) against the human gold standard on the held-out test passages. The seeded-error ablation injects known defects into an export-ready bundle and records whether the gates flip the export decision to blocked with enforcement enabled versus disabled. Full detail is in the paper's Materials and methods.

## JANUS in operation
The same contract governs a non-qualitative setting: public situation reports from an operational wildfire and flood early warning model. Every figure traces to a model run and its configuration, every report ends with binding falsifiable tests, and the scoring, retractions and corrections are published. See [capybara-ews](https://github.com/alejandrofeged/capybara-ews).

## Citation
If you use this software or data, please cite the paper and the archived release:
- Feged-Rivadeneira, A. *JANUS: An Enforceable, Auditable Reference Implementation for Large Language Model–Assisted Qualitative Analysis.* (Under review, PeerJ Computer Science.)
- Archived release: Zenodo, DOI 10.5281/zenodo.21170613.
- Earlier framework preprint: Research Square, DOI 10.21203/rs.3.rs-7580516/v1.

A machine-readable citation is provided in `CITATION.cff`.

## License and contribution guidelines
- **License:** see `LICENSE` (code released under an open licence; released artefacts and bundles under CC BY 4.0). Third-party corpora retain their own licences (OSMI: CC BY-SA 4.0; gold standard: per its original release).
- **Contributions:** issues and pull requests are welcome. Please run `pytest -q` before submitting, keep changes covered by tests, and ensure any new artefact type ships with its JSON schema and a gate test so the claim–evidence contract remains enforceable.
