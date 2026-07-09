# AI Underwriting

This canonical Chapter 8 pack demonstrates the underwriting path under `P008`.

Deterministic pipeline:
```bash
PYTHONPATH=python python3 -m bil_actuarial.cli bundle examples/ai-underwriting/raw.json \
  --out examples/ai-underwriting/bundle.json

PYTHONPATH=python python3 -m bil_actuarial.cli score examples/ai-underwriting/bundle.json \
  --weights configs/weights/default.yml \
  --out proof_objects/P008-applications/output/ai-underwriting/score.json

PYTHONPATH=python python3 -m bil_actuarial.cli report \
  proof_objects/P008-applications/output/ai-underwriting/score.json \
  --format markdown \
  --profile underwriting \
  --out proof_objects/P008-applications/output/ai-underwriting/report.md

PYTHONPATH=python python3 -m bil_actuarial.cli proof-object \
  --claim P008 \
  --input examples/ai-underwriting/bundle.json \
  --result proof_objects/P008-applications/output/ai-underwriting/score.json \
  --out proof_objects/P008-applications/output/ai-underwriting/run-0001.json
```

Shortcut:
```bash
just reproduce P008
```
