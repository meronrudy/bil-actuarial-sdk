# Repo Hygiene

## Rules
- No theoretical claim without code, tests, outputs, and docs.
- No generated artifacts committed outside `proof_objects/*/output/` and `docs/_static/figures/`.
- No private or real customer data in tracked files.
- No feature merge without code, tests, and documentation landing together.

## Branch Naming
- `feat/*` for product or research feature work
- `fix/*` for corrections
- `docs/*` for documentation-only work
- `research/*` for exploratory or chapter-bound research increments

## Canonical Quality Gates
```bash
just quality
just validate
just reproduce P002
just reproduce P003
just reproduce P004
just reproduce P005
just figures
just docs
```

## Generated Artifact Policy
- Tracked proof artifacts live under `proof_objects/*/output/`.
- Tracked dissertation figures live under `docs/_static/figures/`.
- Curated example fixtures may live under `examples/` when they are intentional, stable interface fixtures rather than scratch outputs.
- Local scratch runs belong in ignored paths such as `artifacts/`, `target/`, or build caches.
