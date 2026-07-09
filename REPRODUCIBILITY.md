# Reproducibility

## Principles
- Every claim is anchored in `proof_objects/`.
- Every generated exemplar must be reproducible from a command in source control.
- Synthetic datasets must declare their generation seed and schema.

## Core Commands
```bash
just quality
just validate
just reproduce P002
just reproduce P003
just reproduce P004
just reproduce P005
just reproduce P006
just reproduce P007
just reproduce P008
just figures
just docs
```

## Deterministic Inputs
- Example bundles live in `examples/`.
- Weights live in `configs/weights/`.
- Simulation configs live in `configs/simulation/`.
- Actuarial report policy lives in `configs/risk/`.

## Canonical Chapter 8 Packs
- `examples/ai-underwriting/`
- `examples/ai-reserving/`
- `examples/ai-audit-assurance/`

`examples/claims-triage/` remains supplementary and is excluded from canonical `P008` validation.
