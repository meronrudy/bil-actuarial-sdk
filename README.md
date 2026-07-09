# BIL Actuarial SDK

## Thesis
AI decisions become insurable only when their evidentiary invariants survive institutional transformation.

## What This SDK Does
- Builds deterministic evidence bundles
- Computes invariant vectors
- Computes Evidence Preservation Index (EPI)
- Computes Institutional Holonomy Score (IHS)
- Generates proof objects that bind claims to code, tests, and outputs
- Produces actuarial-style underwriting and reserve summaries
- Publishes dissertation-oriented documentation from the same repository

## Repository Roles
1. Actuarial SDK
2. PhD research artifact
3. Proof-object registry
4. Documentation and dissertation companion site

Implemented proof claims currently run from `P002` through `P008`. `P001` remains draft.

## Dissertation Map
| Chapter | Topic | Module | Proof Object |
| --- | --- | --- | --- |
| 1 | Evidence preservation risk | `docs/theory/problem.md` | `P001` |
| 2 | Transported decision | `crates/bil-core` | `P002` |
| 3 | Invariant geometry | `crates/bil-evidence`, `crates/bil-epi` | `P002`, `P003` |
| 4 | Institutional holonomy | `crates/bil-holonomy` | `P003` |
| 5 | Evidence failure loss | `crates/bil-risk` | `P004` |
| 6 | Simulation and TVaR | `simulations/` | `P005` |
| 7 | Deterministic evidence infrastructure | `crates/bil-report`, `crates/bil-wasm` | `P006`, `P007` |
| 8 | Underwriting, reserving, audit | `examples/`, `reports/` | `P008` |

## Quickstart
```bash
PYTHONPATH=python python3 -m bil_actuarial.cli score examples/ai-credit-decision/bundle.json \
  --weights configs/weights/default.yml \
  --out artifacts/score.json

PYTHONPATH=python python3 -m bil_actuarial.cli proof-object \
  --claim P003 \
  --input examples/ai-credit-decision/bundle.json \
  --result artifacts/score.json \
  --out proof_objects/P003-institutional-holonomy/output/run-0001.json

just reproduce P003
just figures
```

## Canonical Application Packs
- `examples/ai-underwriting/`
- `examples/ai-reserving/`
- `examples/ai-audit-assurance/`

`examples/claims-triage/` remains supplementary and is no longer part of the canonical `P008` proof chain.

## Quality Gates
```bash
just quality
just validate
just docs
```

If `just` is not installed locally, use the equivalent `make quality`, `make validate`, and `make docs`.

## Reproduce the Research Spine
- `just quality` runs lint, format, test, Rust, and hygiene gates.
- `just validate` validates schemas, registry, docs, examples, and repo policy.
- `just reproduce P003` recomputes the sample holonomy result and report.
- `just reproduce P005` recomputes the simulation study output.
- `just reproduce P006` recomputes the reconstructability check for the canonical audit-assurance pack.
- `just reproduce P007` recomputes the deterministic SDK manifest.
- `just reproduce P008` recomputes the official underwriting, reserving, and audit-assurance packs.
- `just figures` refreshes dissertation figure assets.

## Proof Object Standard
Every proof object links:
- a stable claim identifier
- a mathematical formulation
- executable code
- tests
- example inputs
- generated outputs
- dissertation references
- a reproducibility command

## Repo Hygiene
See [REPO_HYGIENE.md](/Users/mini/untitled%20folder%2011/REPO_HYGIENE.md) for branch naming, generated-artifact rules, and required quality gates.

## Citation
See [CITATION.cff](/Users/mini/untitled%20folder%2011/CITATION.cff) and [codemeta.json](/Users/mini/untitled%20folder%2011/codemeta.json).
