# Simulation Study

## Claim
Lower EPI and higher IHS should worsen expected loss and TVaR under fixed model error assumptions.

## Inputs
- Simulation config: `configs/simulation/tvar.yml`
- Example notebooks: `notebooks/03_tvar_simulation.ipynb`
- Proof object: `P005`

## Execution
Run `PYTHONPATH=python python3 -m bil_actuarial.cli simulate configs/simulation/tvar.yml --out artifacts/simulation.json` for the deterministic simulation artifact.
