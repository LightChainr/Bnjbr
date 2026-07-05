# BNJBR Method Overview

## Purpose

BNJBR estimates where a target manuscript sits relative to a deliberately constructed near-journal comparator pool. The output is a relative benchmark, not a prediction of editorial acceptance.

## Workflow summary

1. Define the target journal, article type, topic scope, year window, and comparator count.
2. Retrieve recent OA comparators, preferring target-journal and topically close papers.
3. Record controller-only journal metadata in `private_selection_notes.csv`.
4. Extract only abstract plus manuscript body text from each paper.
5. De-identify the text into a standardized dossier.
6. Run a text-only de-identification attack check.
7. Close retrieval and de-identification context.
8. Blind-score the anonymized dossiers with fresh reviewer agents.
9. Aggregate scores with evidence-level weighting, comparator-pool accounting, and agreement checks.
10. Render machine-readable outputs and HTML review portals.

## Why BNJBR exists

Directly asking a model whether a manuscript should be submitted to a journal usually mixes:

- latent prestige priors
- leaked journal identity
- inconsistent comparator sets
- unstable narrative judgments

BNJBR tries to control those problems by:

- constructing an explicit comparator pool
- blinding reviewer agents to identity and journal metadata
- separating controller-only metadata from blind-review text
- surfacing evidence-level asymmetry and pool composition

## Target outputs

The workflow reports:

- scientific merit percentile within the scored comparator set
- journal-fit percentile within the scored comparator set
- publication-risk level
- submission-readiness score
- agreement and reliability diagnostics
- sensitivity analyses against comparator-cluster dependence

## What BNJBR does not claim

BNJBR does not claim to recover:

- true editorial decisions
- desk rejection probability
- acceptance probability
- generalizable ranking outside the included comparator set
