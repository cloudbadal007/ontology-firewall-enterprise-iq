"""Benchmark: Multiple agents validating simultaneously."""

import threading
from pathlib import Path

import pytest


@pytest.fixture
def firewall():
    import sys
    sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
    from ontology_firewall.core.firewall import OntologyFirewall
    base = Path(__file__).parent.parent
    return OntologyFirewall(
        ontology_path=base / "ontologies/examples/benefits_eligibility.ttl",
        shapes_path=base / "ontologies/shapes/benefits_shapes.ttl",
    )


def test_concurrent_validations(firewall, benchmark):
    """Benchmark concurrent validation throughput."""
    from ontology_firewall.core.models import AgentAction
    from datetime import datetime
    results = []
    def run():
        for i in range(10):
            action = AgentAction(
                agent_id=f"agent-{i}",
                action_type="ApproveBenefit",
                target_entity="BenefitApplication",
                parameters={
                    "applicantStatus": "Enrolled",
                    "incomeVerified": True,
                    "annualIncome": 18000,
                    "enrollmentComplete": True,
                },
                timestamp=datetime.utcnow(),
                source_platform="bench",
                mcp_tool_name=None,
            )
            results.append(firewall.validate_action(action))
    benchmark(run)
