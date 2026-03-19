# Contributing to Ontology Firewall for Enterprise IQ

Thank you for your interest in contributing!

## Setup

```bash
git clone https://github.com/cloudbadal007/ontology-firewall-enterprise-iq.git
cd ontology-firewall-enterprise-iq
pip install -e ".[dev]"
```

## Running Tests

```bash
pytest tests/ -v
make test
```

## Code Style

- Use `ruff` for linting and formatting.
- Type hints on all function signatures.
- Docstrings (Google style) on all public classes and methods.

## Pull Request Process

1. Fork the repository.
2. Create a feature branch.
3. Make changes with tests.
4. Run `make lint` and `make test`.
5. Submit a PR with a clear description.

## Adding New Ontologies

Place new OWL files in `ontologies/examples/` and corresponding SHACL shapes in `ontologies/shapes/`.
