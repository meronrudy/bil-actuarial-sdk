# Applications

## Claim
The same evidence-risk engine should support underwriting, reserving, and audit-assurance workflows without breaking reproducibility.

## Why These Three Packs
- Underwriting shows how evidentiary quality affects selection, monitoring, and intervention posture.
- Reserving shows how the same metrics alter reserve adjustment and tail interpretation.
- Audit assurance shows how proof linkage and reconstructability become reviewable assurance artifacts.

`claims-triage` remains in the repository as a supplementary example, but it is no longer part of the canonical Chapter 8 proof chain.

## Shared Pipeline
Every canonical application pack follows the same deterministic path:
1. Source input in `examples/.../raw.json`
2. Canonical bundle in `examples/.../bundle.json`
3. Score in `proof_objects/P008-applications/output/.../score.json`
4. Actuarial report in `proof_objects/P008-applications/output/.../report.json`
5. Proof object in `proof_objects/P008-applications/output/.../run-0001.json`

Reproduce the full application chapter with:

```bash
just reproduce P008
```

## Canonical Packs
- Underwriting pack: see [Underwriting](../examples/underwriting.md)
- Reserving pack: see [Reserving](../examples/reserving.md)
- Audit assurance pack: see [Audit Assurance](../examples/audit-assurance.md)

## Dissertation Link
The application chapter is implemented under `P008`, which now records separate runnable outputs for each canonical pack under a single Chapter 8 claim.
