# Cover letter — PeerJ Computer Science

Dear Editors,

I am pleased to submit "JANUS: An Enforceable, Auditable Reference Implementation for Large Language Model–Assisted Qualitative Analysis" for consideration as a research article in *PeerJ Computer Science*.

The manuscript presents a reference implementation that makes the auditability of LLM-assisted qualitative analysis machine-checkable rather than merely documented. It turns a set of quality gates and a claim–evidence contract into an executable validator that ingests a bundle of analysis artefacts, validates them against normative JSON schemas, and returns a single export decision that is permitted only when every gate passes. The command-line entry point exits with a non-zero status when export is blocked, so the contract runs unchanged in continuous integration. The software, its schemas, the worked-example artefacts, the ingestion and coding pipelines, the benchmark harness, and the seeded-error protocol are released as an installable package with a passing test suite, so that every result reported in the paper can be reproduced.

The evaluation is deliberately explicit about what it does and does not establish, which I hope fits the journal's soundness-based criteria. Applied to a worked-example bundle assembled from the framework's own artefact conventions, the validator caught four classes of conformance failure that are easy to introduce; a corrected bundle passed all gates. Using its own agreement code, the implementation reproduced a previously published reliability benchmark on an independent human gold standard, which both locates the contribution and provides an external check on the code: the reliability of LLM coding is reproduced rather than claimed as novel, and the contribution is the enforceable audit layer around coding. A seeded-error ablation confirms that the gates intercept a battery of injected defects that an unenforced pipeline accepts.

I state the limitations plainly. Inter-coder agreement on the new corpus awaits a second human coder; the ablation demonstrates a mechanism rather than a validated detection rate, with the blinded study scoped in the supplementary protocol; and, because commercial models are not bit-reproducible, the reproducibility claim is restricted to the audit trail and the gate decisions rather than to model generation.

I believe the work suits *PeerJ Computer Science* because its central contribution is research software for reproducible, provenance-aware analysis, and because the FAIR and nanopublication machinery it builds on has a natural home in this venue.

The manuscript is original, is not under consideration elsewhere, and has a single author. A conceptual description of the framework is available as a preprint on Research Square (DOI: 10.21203/rs.3.rs-7580516/v1); the present manuscript is a substantially expanded and distinct work centred on the reference implementation and its empirical evaluation, and I am glad to clarify the relationship for the editorial record. I declare no competing interests and received no specific funding for this work.

Thank you for considering the manuscript.

Sincerely,

Alejandro Feged-Rivadeneira
ORCID: 0000-0001-8649-4213
Escuela de Ciencias Sociales y Gobierno, Tecnológico de Monterrey
alejandrofeged@tec.mx
