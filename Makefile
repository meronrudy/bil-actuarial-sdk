PYTHONPATH=python

.PHONY: quality test validate docs figures reproduce registry bootstrap

bootstrap:
	python3 -m pip install -e ".[dev,docs]"
	pre-commit install

quality:
	PYTHONPATH=$(PYTHONPATH) python3 -m pytest
	python3 -m ruff check .
	python3 -m ruff format --check .
	cargo fmt --check
	cargo clippy --workspace --all-targets -- -D warnings
	cargo test --workspace
	PYTHONPATH=$(PYTHONPATH) python3 -m bil_actuarial.cli check-hygiene

test:
	PYTHONPATH=$(PYTHONPATH) python3 -m pytest
	cargo test --workspace

validate:
	PYTHONPATH=$(PYTHONPATH) python3 -m bil_actuarial.cli validate-schemas
	PYTHONPATH=$(PYTHONPATH) python3 -m bil_actuarial.cli validate-registry
	PYTHONPATH=$(PYTHONPATH) python3 -m bil_actuarial.cli validate-docs
	PYTHONPATH=$(PYTHONPATH) python3 -m bil_actuarial.cli validate-examples
	PYTHONPATH=$(PYTHONPATH) python3 -m bil_actuarial.cli check-hygiene

docs:
	PYTHONPATH=$(PYTHONPATH) python3 -m bil_actuarial.cli build-docs

figures:
	PYTHONPATH=$(PYTHONPATH) python3 -m bil_actuarial.cli figures

reproduce:
	PYTHONPATH=$(PYTHONPATH) python3 -m bil_actuarial.cli reproduce $(CLAIM)

registry:
	PYTHONPATH=$(PYTHONPATH) python3 -m bil_actuarial.cli validate-registry
