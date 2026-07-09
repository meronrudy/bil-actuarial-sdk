# API

The primary executable surface is the Python CLI in `python/bil_actuarial/cli.py`.

Stable commands:
- `bundle`
- `invariants`
- `score`
- `proof-object`
- `report`
- `simulate`
- `validate-registry`
- `validate-docs`
- `validate-schemas`
- `validate-examples`
- `check-hygiene`
- `reproduce`
- `figures`
- `build-docs`

Profile-aware Markdown reports are available through:
- `report --format markdown --profile underwriting`
- `report --format markdown --profile reserving`
- `report --format markdown --profile audit-assurance`

Rust crates currently provide module boundaries and future portability targets for the larger workspace.
