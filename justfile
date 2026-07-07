set shell := ["bash", "-uc"]

default:
  @just --list

bootstrap:
  python3 -m pip install -e ".[dev,docs]"
  pre-commit install

quality:
  PYTHONPATH=python python3 -m pytest
  python3 -m ruff check .
  python3 -m ruff format --check .
  cargo fmt --check
  cargo clippy --workspace --all-targets -- -D warnings
  cargo test --workspace
  PYTHONPATH=python python3 -m bil_actuarial.cli check-hygiene

test:
  PYTHONPATH=python python3 -m pytest
  cargo test --workspace

validate:
  PYTHONPATH=python python3 -m bil_actuarial.cli validate-schemas
  PYTHONPATH=python python3 -m bil_actuarial.cli validate-registry
  PYTHONPATH=python python3 -m bil_actuarial.cli validate-docs
  PYTHONPATH=python python3 -m bil_actuarial.cli validate-examples
  PYTHONPATH=python python3 -m bil_actuarial.cli check-hygiene

docs:
  PYTHONPATH=python python3 -m bil_actuarial.cli build-docs

figures:
  PYTHONPATH=python python3 -m bil_actuarial.cli figures

reproduce claim:
  PYTHONPATH=python python3 -m bil_actuarial.cli reproduce {{claim}}
