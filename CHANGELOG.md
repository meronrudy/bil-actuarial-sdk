# Changelog

## Unreleased
- Promoted `P008` to an experimental multi-run application claim with canonical underwriting, reserving, and audit-assurance packs.
- Added profile-aware Markdown report rendering while keeping the JSON actuarial report contract unchanged.
- Reworked Chapter 8 documentation, examples, and validation so `just reproduce P008` rebuilds the official trio end to end.
- Implemented `P006` as a reconstructability check over the canonical audit-assurance pack.
- Implemented `P007` as a deterministic SDK manifest derived from repo truth.
- Promoted Chapter 7 documentation and reproducibility surfaces so the implementation chapter links directly to executable outputs.

## 0.1.0 - 2026-07-06
- Initialized the monorepo as an actuarial SDK and dissertation proof archive.
- Added schemas, docs skeleton, proof-object registry, Python CLI, Rust workspace, and CI workflows.
- Added strict repo hygiene policy, Python/Rust quality gates, schema validation, simulation support, and Jupyter Book build wiring.
