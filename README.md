# janus-validator

An enforceable reference implementation of the JANUS quality gates, claim-evidence
contract, and reliability metrics for LLM-assisted qualitative analysis.

This package is the operational answer to the reviewer question "you say the gates
are enforced, but what enforces them?" It turns the JANUS schemas (Appendix B) and
quality gates (Methods 8, Appendix B.3) into code that ingests an artefact bundle,
runs every gate, and returns a binary export decision. Export is ALLOWED only when
all gates pass; the CLI exits non-zero on BLOCKED so it drops into CI unchanged.

## Install
```
pip install -e .
```

## Validate a bundle
```
janus-validate examples/corrected      # -> EXPORT: ALLOWED (exit 0)
janus-validate examples/as_published    # -> EXPORT: BLOCKED (exit 1)
```

`examples/as_published` is the paper's Appendix C artefact set transcribed
verbatim. Running the validator against it surfaces four defect classes in the
published example: every coded segment omits the `start`/`end` offsets its own
Appendix B schema requires, and the privacy, reference, and disclosure artefacts
the gates mandate were never produced. `examples/corrected` is the conformant
bundle that passes 8/8 gates.

## Gates implemented
schema conformance, privacy, coding coverage, traceability
(archetype -> theme -> code -> segment), claim-evidence contract, adversarial
(no open high/critical issues), reference completeness, AI-use disclosure.

## Reliability metrics
`cohen_kappa`, `krippendorff_alpha_nominal` (from scratch, self-tested), and
`reproducibility_report`, which groups prompt logs by input and parameters and
reports whether output hashes are stable, so nondeterminism can be measured rather
than assumed away.

## Seeded-error ablation
`seeded_errors/inject.py` injects known defects and reports catch rate with gates
enabled versus disabled. `seeded_errors/protocol.md` is the manuscript-ready study
design, including the strata needed to avoid a circular result. Run:
```
python seeded_errors/inject.py
```

## Tests
```
pytest
```
