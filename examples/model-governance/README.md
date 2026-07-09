# Model Governance

This is a supplementary legacy example. Its reusable content has been migrated into the canonical `examples/ai-audit-assurance/` pack for `P008`.

Reproduce:
```bash
PYTHONPATH=python python3 -m bil_actuarial.cli score examples/model-governance/bundle.json \
  --weights configs/weights/default.yml \
  --out /tmp/model-governance-score.json
```
