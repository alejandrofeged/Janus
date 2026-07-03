# Seeded-Error Ablation: Protocol for Evaluating JANUS Quality Gates

## Purpose

The central empirical claim of the JANUS framework is that its enforced quality
gates and claim-evidence contract improve the integrity of LLM-assisted
qualitative analysis. That claim is only meaningful if the gates demonstrably
intercept defects that an unenforced pipeline would allow to pass. The seeded-error
ablation described here is designed to test exactly that proposition, and to do so
in a way that a skeptical reviewer cannot dismiss as circular. The mechanism check
bundled with the reference implementation shows that gates in the enabled
configuration block eight of eight targeted defects while a permissive baseline
blocks none, but that result is a sanity check on wiring rather than a scientific
finding. The protocol below specifies the study that turns the mechanism into
evidence.

## Design

The evaluation is a paired ablation over a corpus of qualitative artefacts. Each
seeded defect is injected into an otherwise export-ready artefact bundle, and the
bundle is then processed twice under identical inputs: once with the full JANUS
gate set enabled, and once with enforcement disabled so that any well-formed
bundle exports. A defect is recorded as caught when the export decision flips from
allowed to blocked. The primary outcome is the catch rate under each configuration,
reported as a paired contingency across the full defect set. Because the two
configurations are applied to the same corrupted bundles, the comparison is exact
and the appropriate significance test for the difference in catch rates is
McNemar's test on the discordant pairs, reported alongside an exact confidence
interval on the difference.

## Avoiding a circular result

A defect taxonomy that contains only failures each gate was built to detect will
produce a catch rate near unity by construction, and a reviewer will say so. The
protocol therefore requires the seeded-error set to span three strata rather than
one. The first stratum contains gate-targeted defects, meaning failures that map
directly onto a specific binding rule, such as a fabricated citation, an
unsupported theme, an archetype asserted without evidence, an omitted privacy
action, an open critical review issue, a schema violation, an orphaned code, or a
removed disclosure. The second stratum contains subtle defects that the gates are
not expected to catch, such as a plausible but incorrect paraphrase inside a coded
quotation, a mislabelled but structurally valid code assignment, or a theme whose
supporting segments resolve correctly yet do not substantively support the theme.
This stratum measures the true ceiling of what structural enforcement can achieve
and forces an honest statement of the method's limits. The third stratum contains
clean decoys, meaning bundles with no injected defect, which are processed to
measure the false-block rate. Over-blocking is a real cost of enforcement, and a
framework that blocks valid exports is as much a failure as one that passes
defective ones. Reporting sensitivity without specificity would overstate the
method's value.

## Blinding and injection

To remove experimenter bias in defect construction and adjudication, defect
injection and outcome adjudication are separated. One team member constructs the
seeded-error set and records the ground truth. A second person, blind to which
bundles carry which defects and to whether any given bundle is a decoy, runs the
pipeline and records the export decisions. Adjudication of whether a subtle defect
was substantively caught, as opposed to incidentally blocked by an unrelated gate,
is performed against the recorded gate-level findings rather than the binary export
flag alone. Defects are injected one at a time for the primary analysis so that
catch attribution is unambiguous, and a secondary analysis injects randomly drawn
combinations to confirm that gate interactions do not mask individual failures.

## Corpus and sampling

The corpus is the full set of open-text responses from the Open Sourcing Mental
Illness Mental Health in Tech Survey for the target field, rather than the five
hand-selected responses used in the illustrative walkthrough. The sampling rule
that defines which free-text items enter the analytic set is documented in the
requirements artefact and reported in the manuscript, and the analytic sample size
is fixed before coding begins so that the coded-segment count is not adjusted post
hoc. A human gold-standard coding of a documented subset provides the reference
against which the LLM-assisted pass is measured for inter-coder agreement.

## Metrics

For the gate-targeted and subtle strata combined, the study reports sensitivity as
the proportion of injected defects that produced a blocked export, disaggregated by
stratum so that the difference between defects the gates target and defects they do
not is visible rather than averaged away. For the decoy stratum, the study reports
the false-block rate. Gate-level attribution is reported by recording which gate
raised the blocking finding for each caught defect, which allows the manuscript to
show that the claim-evidence contract, the reference gate, and the schema check
carry most of the enforcement load and to identify any gate that never fires. Where
a human baseline is available, the catch rate of unaided human review on the same
seeded-error set is reported so that the comparison is against realistic practice
rather than against a null pipeline alone.

## Reproducibility

Because the seeded-error harness operates on fixed artefact bundles rather than on
live model generations, its outputs are fully deterministic and its results
reproduce exactly across runs. This is reported explicitly to draw the distinction
the framework depends on: the analytic generation step is not bit-reproducible on
commercial models, whereas the enforcement and audit layer is. The reproducibility
claim in the manuscript is therefore restricted to the audit trail and the gate
decisions, and the generation step is characterised empirically through the
output-variance measurement rather than asserted to be deterministic.
