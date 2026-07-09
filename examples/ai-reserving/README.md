# AI Reserving

This canonical Chapter 8 pack demonstrates the reserving path under `P008`.

Deterministic pipeline:
```bash
PYTHONPATH=python python3 -m bil_actuarial.cli bundle examples/ai-reserving/raw.json \
  --out examples/ai-reserving/bundle.json

PYTHONPATH=python python3 -m bil_actuarial.cli score examples/ai-reserving/bundle.json \
  --weights configs/weights/default.yml \
  --out proof_objects/P008-applications/output/ai-reserving/score.json

PYTHONPATH=python python3 -m bil_actuarial.cli report \
  proof_objects/P008-applications/output/ai-reserving/score.json \
  --format markdown \
  --profile reserving \
  --out proof_objects/P008-applications/output/ai-reserving/report.md

PYTHONPATH=python python3 -m bil_actuarial.cli proof-object \
  --claim P008 \
  --input examples/ai-reserving/bundle.json \
  --result proof_objects/P008-applications/output/ai-reserving/score.json \
  --out proof_objects/P008-applications/output/ai-reserving/run-0001.json
```

Shortcut:
```bash
just reproduce P008
```
