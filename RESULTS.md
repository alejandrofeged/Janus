# Results

This section reports the empirical evaluation of JANUS. Rather than a single
illustrative pass, the framework was exercised in four ways: by turning its own
quality gates into an executable validator and running that validator against the
artefacts published in the original demonstration; by ingesting and coding a fresh
corpus of open-text survey responses; by benchmarking large language model coding
against an independent human gold standard; and by an ablation that tests whether
the enforced gates intercept defects that an unenforced pipeline would pass. All
numbers reported below were produced by the accompanying reference implementation
and are reproducible from the released code and artefacts.

## Executable enforcement and framework self-application

The quality gates described in the Methods were implemented as a validator that
ingests a bundle of JANUS artefacts, checks each against its normative schema,
evaluates the six gates and the claim-evidence and traceability contracts, and
returns a single export decision that is permitted only when every gate passes.
The command-line entry point exits with a non-zero status when export is blocked,
so the contract runs unchanged in a continuous-integration setting. This makes the
word "enforced" operational rather than aspirational: nothing in the pipeline is
advisory.

Applying the validator to the artefacts of the framework's own worked example was
informative. Four of the eight gates blocked export. Every coded segment in the
published example omitted the character-offset fields that the normative schema
marks as required, so the schema gate failed. The privacy, reference, and
disclosure gates failed because the corresponding machine-readable artefacts,
though described in prose, were never produced as structured objects. A corrected
bundle, in which the offsets were supplied and the three missing artefacts were
generated, passed all eight gates. The exercise demonstrates the intended
behaviour directly: a framework that claims auditability should be able to detect
where its own outputs fall short of that claim, and here it did.

A second observation emerged from the traceability contract. The schemas do not
pin whether codes are referenced by identifier or by human-readable label, and the
worked example referenced them by label while keying the codebook on identifier.
The validator surfaces this as an ambiguity warning and recommends canonical
identifier references. The corrected artefacts adopt identifier references and the
warning clears.

## Corpus preparation and first-pass coding

To exercise the pipeline on data it had not been built around, the framework was
applied to the open-text responses of the 2017 Open Sourcing Mental Illness Mental
Health in Tech Survey, released under a Creative Commons Attribution-ShareAlike 4.0
licence. We note in passing that the licence is share-alike rather than plain
attribution, a distinction that propagates to any redistributed derivative and was
corrected in the artefact metadata.

Ingestion of the free-text field asking what the industry and employers could do to
improve mental health support yielded 397 documents of at least forty characters,
each carrying identifier, source, licence, consent, and anonymisation metadata. The
privacy gate did substantive work on this ostensibly anonymised corpus. An
automated scan flagged nine documents; eight were heuristic false positives such as
"Silicon Valley" and "Mental Health", but one contained a genuine personal name,
which was confirmed on review and redacted, and a further response disclosed a
specific diagnosis together with a named healthcare provider. The finding is small
but worth stating plainly: anonymised free text is not free of identifiers, and a
privacy gate that runs before coding is a reasonable safeguard.

A stratified, seeded subset of fifty documents was drawn for coding. First-pass
inductive coding produced fifty-four coded segments under the fixed schema, each
carrying a verbatim quotation with recovered character offsets and referencing
codes by identifier, and the output passed the schema and traceability gates
without warnings. Coding also exposed a characteristic failure mode of first-pass
inductive work: nineteen codes were induced across fifty short responses, several of
them appearing only once. This over-generation is exactly the condition that the
human validation and consolidation step exists to correct, and it is reported here
rather than smoothed away. Inter-coder agreement on this corpus is deferred until a
second human coder applies the shared codebook, since a valid agreement statistic
requires two independent codings of the same units under one instrument.

## Reliability against an independent human gold standard

For a reliability benchmark with a pre-existing human reference, the framework was
evaluated against the released gold-standard coding of Dunivin, a socio-historical
coding task over paragraph-length passages with nine codes. Treating each of the
nine codes as a binary judgment per passage, we computed Cohen's kappa between each
model configuration and the human gold on the held-out test passages used in the
original study.

The results reproduce the published findings. In the best-performing configuration,
per-code prompting with chain-of-thought justification, GPT-4 reached a mean kappa
of 0.68 across the nine codes, with three codes at or near the 0.79 threshold and
eight of nine at or near 0.60, matching the reported headline within rounding at
the two boundary codes. GPT-3.5 achieved a mean kappa of 0.34 in the same
configuration, identical to the published value, which also serves as an external
check on the correctness of the agreement implementation. The improvement from
chain-of-thought justification reproduced as well, raising the GPT-4 mean from 0.59
to 0.68.

One methodological point from this exercise bears directly on the motivation for
JANUS. An initial scoring that inadvertently included the full corpus rather than
the study's held-out test split shifted the apparent reliability enough to change
the qualitative conclusion, including whether the chain-of-thought benefit appeared
at all. The choice of which rows to score is precisely the kind of analytic
decision that is easy to leave undocumented and consequential when left so. A
pipeline that records and enforces such decisions is not bureaucratic overhead; it
is the difference between a reproducible result and an unreproducible one.

## Seeded-error ablation

Finally, the enforcement layer was tested against a taxonomy of realistic failure
modes. Starting from an export-ready bundle, defects were injected one at a time,
including a fabricated citation, a theme supported by a non-existent segment, an
archetype asserted without evidence, an omitted privacy action, an open critical
review issue, a schema violation, an orphaned code, and a removed disclosure. With
the gates enabled, every injected defect flipped the export decision to blocked;
with enforcement disabled, none did. This confirms the mechanism but is not yet the
finished study: because each defect was constructed to target a specific gate, a
catch rate at ceiling is expected by construction. The accompanying protocol
specifies the design needed to make the result evidential, namely blinded
injection, a stratum of subtle defects that the structural gates are not expected
to catch, a stratum of clean decoys to measure the false-block rate, and, where
available, a human baseline. That study is the natural next step and is scoped in
the supplementary protocol.

## Summary

Across the four exercises, the framework detected conformance failures in its own
prior demonstration, surfaced genuine identifiers in an anonymised corpus,
reproduced an independent reliability benchmark using its own metric code, and
demonstrated that its gates intercept a battery of injected defects that an
unenforced pipeline accepts. The reliability of model coding is a borrowed result
that the framework replicates rather than a novel contribution; the contribution is
the enforceable audit layer around coding, and the evaluation above tests that
layer directly.
