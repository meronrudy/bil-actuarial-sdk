# AI Audit Assurance

This canonical Chapter 8 pack demonstrates the audit-and-assurance path under `P008`.

Deterministic pipeline:
```bash
PYTHONPATH=python python3 -m bil_actuarial.cli bundle examples/ai-audit-assurance/raw.json \
  --out examples/ai-audit-assurance/bundle.json

PYTHONPATH=python python3 -m bil_actuarial.cli score examples/ai-audit-assurance/bundle.json \
  --weights configs/weights/default.yml \
  --out proof_objects/P008-applications/output/ai-audit-assurance/score.json

PYTHONPATH=python python3 -m bil_actuarial.cli report \
  proof_objects/P008-applications/output/ai-audit-assurance/score.json \
  --format markdown \
  --profile audit-assurance \
  --out proof_objects/P008-applications/output/ai-audit-assurance/report.md

PYTHONPATH=python python3 -m bil_actuarial.cli proof-object \
  --claim P008 \
  --input examples/ai-audit-assurance/bundle.json \
  --result proof_objects/P008-applications/output/ai-audit-assurance/score.json \
  --out proof_objects/P008-applications/output/ai-audit-assurance/run-0001.json
```

Shortcut:
```bash
just reproduce P008
```
