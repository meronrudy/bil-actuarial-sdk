# Synthetic Data

## Rules
- No real applicants or claimants
- No protected personal data
- No bank-confidential material
- Deterministic generation seed: `7`

## Files
- `credit_decisions_10k.csv`
- `underwriting_decisions_10k.csv`
- `evidence_failure_scenarios.yml`

Generate the CSV seed set with:

```bash
python3 scripts/generate_synthetic_data.py
```
