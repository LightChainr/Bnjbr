# BNJBR Flowchart

```mermaid
flowchart TD
  A[Step 0: Configure run] --> B[Step 1: Agent-led comparator retrieval]
  B --> C[Admin comparator pool]
  C --> D[Randomly assign blinded paper IDs]
  D --> E[Step 2: Dossier extraction and de-identification]
  E --> F[Step 3: No-tool text-only de-identification attack gate]
  F -->|High risk| E
  F -->|Pass| G[Build reviewer packet]
  G --> H[Blind scientific quality scoring]
  G --> I[Anonymous Journal Profile J0]
  I --> J[Journal/profile fit scoring]
  H --> K[Risk and revision scoring]
  J --> K
  K --> L[Aggregation script]
  L --> M{Quality gates pass?}
  M -->|Yes| N[Formal relative benchmark report]
  M -->|No| O[Exploratory report with warnings]
  N --> P[HTML inspection portal]
  O --> P
```

Notes:

- Comparator retrieval may be agent-led and non-deterministic.
- Reliability is judged through inclusion notes, evidence levels, reviewer coverage, gate status, and human inspection.
- Reviewer agents must not receive admin metadata.
