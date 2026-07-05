# BNJBR Limitations

## Scope limitation

BNJBR is a relative benchmarking workflow. It is only as informative as the comparator set it is given.

## Major limitations

1. Comparator-pool dependence

Percentiles are defined relative to the included pool. Different pools can move the target position materially.

2. Evidence-level asymmetry

Even with weighting, a target manuscript scored from full text can still benefit when some comparators are only available as abstracts or metadata.

3. Reviewer-model instability

Agent agreement can fail even under a fixed prompt. BNJBR therefore downgrades low-agreement runs instead of forcing a hard ranking.

4. Retrieval may be non-deterministic

In `agent_led_auditable` mode, comparator retrieval is not guaranteed to be replayable step-for-step. Reliability therefore depends on explicit inclusion notes, audit logs, human checking, and downstream gate results.

5. Blindness is procedural and text-level, not world-level

The de-identification gate tests whether identity leaks from the anonymized text alone. It does not prove that a motivated external searcher cannot recover the paper from the broader web, and the workflow itself does not provide hard technical isolation across agents.

6. Retrospective evaluation is not acceptance prediction

Using already published papers can evaluate journal-tier recovery and near-journal fit recovery, but it cannot estimate real submission acceptance probabilities because rejected manuscripts are not represented.

7. Domain transfer risk

Dimension weights and prompt behavior may not transfer cleanly across fields, article types, or journals with very different editorial norms.

## Recommended interpretation

Treat BNJBR as a structured pre-submission review aid. Treat formal runs as stronger than exploratory runs, but still subordinate to human editorial and peer-review outcomes.
