"""Benchmark: SHACL validation latency per action."""

import time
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


def test_validation_latency_benchmark(firewall, benchmark):
    """Benchmark single validation latency."""
    from ontology_firewall.core.models import AgentAction
    from datetime import datetime
    action = AgentAction(
        agent_id="bench",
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
    result = benchmark(firewall.validate_action, action)
    assert result.deterministic
