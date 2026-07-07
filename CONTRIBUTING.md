# Contributing

## Ground Rules
- Preserve the proof chain: no claim without code, tests, outputs, and docs.
- Prefer additive changes to proof objects over rewriting history.
- Keep synthetic data deterministic and public-safe.
- Update `proof_objects/registry.jsonl` when introducing or revising a claim.
- Use branch names `feat/*`, `fix/*`, `docs/*`, or `research/*`.

## Development Loop
1. Add or update the relevant schema, code, test, example, and doc.
2. Run `just quality`.
3. Run `just validate`.
4. If a figure or exemplar output changed, run `just figures` or `just reproduce <CLAIM>`.
5. Ensure generated outputs only land in `proof_objects/*/output/` or `docs/_static/figures/`.
