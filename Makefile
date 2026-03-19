.PHONY: install test lint format demo clean

install:
	pip install -e ".[dev]"

test:
	pytest tests/ -v --cov=src/ontology_firewall --cov-report=term-missing

test-unit:
	pytest tests/unit/ -v

test-integration:
	pytest tests/integration/ -v

test-scenarios:
	python -m tests.scenarios.contextually_insane_agent
	python -m tests.scenarios.multi_agent_hallucination

lint:
	ruff check src/ tests/
	mypy src/

format:
	ruff format src/ tests/

demo:
	python scripts/demo.py

benchmark:
	pytest benchmarks/ -v --benchmark-only

clean:
	rm -rf __pycache__ .pytest_cache .mypy_cache .ruff_cache dist build *.egg-info
	rd /s /q __pycache__ .pytest_cache .mypy_cache .ruff_cache 2>nul || true
	rd /s /q dist build *.egg-info 2>nul || true
