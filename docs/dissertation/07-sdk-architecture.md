# SDK Architecture

## Claim
The theory can be implemented as deterministic evidence infrastructure.

## Chapter 7 Outputs
- `P006` operationalizes reconstructability as an executable check over the canonical audit-assurance pack.
  Output: [reconstructability_check.json](../../proof_objects/P006-sdk-reconstructability/output/reconstructability_check.json)
- `P007` operationalizes deterministic evidence infrastructure as a stable SDK inventory artifact.
  Output: [sdk_manifest.json](../../proof_objects/P007-deterministic-evidence-infrastructure/output/sdk_manifest.json)

## Deterministic Surface
- The public command surface is emitted by the SDK manifest rather than described only in prose.
- Versioned schemas remain the stable contract between raw decision inputs, proof objects, and downstream reports.
- Reconstructability is tested by proving the canonical proof object can be recomputed from the same bundle, score, and refs without drift.

## Modules
- Python control plane: `python/bil_actuarial/cli.py`, `python/bil_actuarial/reconstructability.py`, `python/bil_actuarial/sdk_manifest.py`
- Rust portability boundaries: `crates/bil-report`, `crates/bil-wasm`
- Proof objects: `P006`, `P007`

## Reproduce
```bash
just reproduce P006
just reproduce P007
```
