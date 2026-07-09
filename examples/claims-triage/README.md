# Claims Triage

This is a supplementary example. It remains in the repository as a path-aware evidentiary workflow, but it is not part of the canonical `P008` Chapter 8 proof chain.

Reproduce:
```bash
PYTHONPATH=python python3 -m bil_actuarial.cli score examples/claims-triage/bundle.json \
  --weights configs/weights/default.yml \
  --out /tmp/claims-triage-score.json
```
