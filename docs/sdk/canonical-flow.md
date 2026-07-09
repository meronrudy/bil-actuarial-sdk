# Canonical Flow

The canonical transported-decision workflow is:

1. Source input: `examples/ai-credit-decision/raw.json`
2. Normalized bundle: `examples/ai-credit-decision/bundle.json`
3. Invariant projection: `proof_objects/P002-transported-decision/output/invariant_vector.json`
4. EPI/IHS score: `proof_objects/P003-institutional-holonomy/output/sample_result.json`
5. Actuarial report: `proof_objects/P004-evidence-failure-loss/output/actuarial_report.json`
6. Simulation study: `proof_objects/P005-tvar-ordering/output/simulation_result.json`
7. Application packs: `proof_objects/P008-applications/output/...`

## Commands
```bash
just reproduce P002
just reproduce P003
just reproduce P004
just reproduce P005
just reproduce P008
```
