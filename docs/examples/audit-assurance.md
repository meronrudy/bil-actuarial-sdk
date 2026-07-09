# Audit Assurance

Canonical pack path: `examples/ai-audit-assurance/`

Artifacts:
- [Source input](../../examples/ai-audit-assurance/raw.json)
- [Canonical bundle](../../examples/ai-audit-assurance/bundle.json)
- [Score output](../../proof_objects/P008-applications/output/ai-audit-assurance/score.json)
- [Report output](../../proof_objects/P008-applications/output/ai-audit-assurance/report.json)
- [Proof object](../../proof_objects/P008-applications/output/ai-audit-assurance/run-0001.json)

Reproduce:

```bash
just reproduce P008
```

This pack treats the generated proof object as part of the assurance surface. The main review question is whether bundle, score, report, and proof remain jointly reconstructable.
