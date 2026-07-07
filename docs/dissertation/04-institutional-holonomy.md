# Institutional Holonomy

## Claim
Evidentiary distortion is measurable over a weighted evidentiary state, and becomes explicitly path-dependent when bundle history is provided.

## Proof Path
1. Example bundle: `examples/ai-credit-decision/bundle.json`
2. Score command: `PYTHONPATH=python python3 -m bil_actuarial.cli score ...`
3. Proof object: `proof_objects/P003-institutional-holonomy/output/run-0001.json`
4. Reproduction command: `just reproduce P003`

## Path Semantics
If `pathHistory` is present in the bundle, the SDK computes holonomy from the maximum of baseline distortion, origin drift, and average step drift. If no path history is provided, the SDK falls back to baseline invariant distortion.
