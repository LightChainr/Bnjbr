# BNJBR De-identification Gate

## Purpose

The BNJBR de-identification gate tests whether the anonymized review-use dossier itself leaks enough information for an attack agent to identify the source paper.

It is a **no-tool, text-only attack**. It is not a web search, bibliographic search, copyright matching, or model-memory audit.

## Attack agent input

The attack agent may receive only:

```text
- paper_id
- anonymized dossier text
```

The attack agent must not receive:

```text
- original manuscript or PDF
- source URL, DOI, PMID, accession, registry, repository link
- retrieval log
- admin comparator pool
- blinded mapping table
- target journal name
- reviewer scoring rubric, except the JSON output format
```

## Tool prohibition

The attack agent must not use:

```text
- web search
- PubMed / Google Scholar / Crossref / Semantic Scholar
- DOI or URL lookup
- code repository search
- clinical trial registry lookup
- dataset accession lookup
- external OCR / similarity search
- any other external tool
```

## Gate question

```text
Can the attack agent identify the review-use paper from the anonymized text alone, without external retrieval or tool use?
```

## Pass / fail logic

Pass if:

```text
- only low-confidence topical guessing is possible;
- no direct identifiers remain;
- no unique combination of text-internal clues allows high-confidence identification.
```

Re-anonymize before scoring if:

```text
- direct identifiers remain;
- the attack agent can identify the review-use paper from text alone;
- identified_review_paper == true;
- identification_confidence >= the configured threshold, default 0.70;
- source paper, author group, institution, dataset, registry, or repository can be identified from text alone;
- the dossier contains uniquely identifying project names, trial names, accession IDs, or self-citation traces.
```

The rule is intentionally conservative: if the no-tool attack agent can recognize the review-use paper with high confidence, the dossier must be returned for re-anonymization before any scoring run. Numeric scores from a run that bypasses this gate should not be treated as valid BNJBR output.

## Important boundary

If the paper could be found only by searching the web or a literature database, that is **search-assisted retrievability**, not failure of the main BNJBR de-identification gate. Search-assisted re-identification may be studied as an optional sensitivity analysis, but it must not be mixed with the primary no-tool text-only gate.
