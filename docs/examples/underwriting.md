# Underwriting

Canonical pack path: `examples/ai-underwriting/`

Artifacts:
- [Source input](../../examples/ai-underwriting/raw.json)
- [Canonical bundle](../../examples/ai-underwriting/bundle.json)
- [Score output](../../proof_objects/P008-applications/output/ai-underwriting/score.json)
- [Report output](../../proof_objects/P008-applications/output/ai-underwriting/report.json)
- [Proof object](../../proof_objects/P008-applications/output/ai-underwriting/run-0001.json)

Reproduce:

```bash
just reproduce P008
```

This pack interprets EPI and IHS as underwriting signals. The main output is whether the case remains preferred, monitoring, or intervention-grade once evidence quality is priced into the workflow.
