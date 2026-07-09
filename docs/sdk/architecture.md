# SDK Architecture

The architecture is organized around deterministic artifacts rather than ad hoc runtime outputs.

## Durable Layers
- Evidence bundles normalize raw institutional decisions into a stable evidentiary object.
- Invariant vectors and scores provide the mathematical state used by the theory chapters.
- Proof objects and reconstructability checks turn those states into auditable research artifacts.
- SDK manifests describe the command, schema, and module surface that makes the repository reproducible as software.

## Canonical Chapter 7 Artifacts
- [P006 reconstructability check](../../proof_objects/P006-sdk-reconstructability/output/reconstructability_check.json)
- [P007 SDK manifest](../../proof_objects/P007-deterministic-evidence-infrastructure/output/sdk_manifest.json)

## Portability Boundaries
- `crates/bil-report` remains the report-side Rust boundary.
- `crates/bil-wasm` remains the browser-verification Rust boundary.
- Python remains the implementation authority until the contracts stop moving.
