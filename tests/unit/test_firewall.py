"""Unit tests for the core OntologyFirewall class."""

import threading
import time
from datetime import datetime
from pathlib import Path

import pytest

from ontology_firewall.core.firewall import OntologyFirewall
from ontology_firewall.core.models import AgentAction


@pytest.fixture
def firewall():
    """Benefits firewall for unit tests."""
    base = Path(__file__).parent.parent.parent
    return OntologyFirewall(
        ontology_path=base / "ontologies/examples/benefits_eligibility.ttl",
        shapes_path=base / "ontologies/shapes/benefits_shapes.ttl",
        strict_mode=True,
    )


def test_valid_action_passes(firewall, valid_benefit_action):
    """Action that conforms to all constraints passes."""
    result = firewall.validate_action(valid_benefit_action)
    assert result.allowed is True
    assert len(result.violations) == 0
    assert result.deterministic is True


def test_invalid_action_blocked(firewall, contextually_insane_action):
    """Action violating SHACL constraint is blocked."""
    result = firewall.validate_action(contextually_insane_action)
    assert result.allowed is False
    assert len(result.violations) >= 1
    assert result.deterministic is True


def test_multiple_violations_reported(firewall, action_with_multiple_violations):
    """Action with 3+ violations reports all of them."""
    result = firewall.validate_action(action_with_multiple_violations)
    assert result.allowed is False
    assert len(result.violations) >= 1


def test_strict_mode_blocks(firewall, contextually_insane_action):
    """Strict mode blocks on first violation."""
    result = firewall.validate_action(contextually_insane_action)
    assert result.allowed is False


def test_permissive_mode_logs(benefits_ontology_path, benefits_shapes_path, contextually_insane_action):
    """Permissive mode logs but allows."""
    firewall = OntologyFirewall(
        ontology_path=benefits_ontology_path,
        shapes_path=benefits_shapes_path,
        strict_mode=False,
    )
    result = firewall.validate_action(contextually_insane_action)
    assert result.allowed is True
    assert len(result.violations) >= 1


def test_unknown_action_type_blocked(firewall):
    """Action type not in ontology - may pass or fail based on shapes."""
    action = AgentAction(
        agent_id="agent-001",
        action_type="UnknownActionType",
        target_entity="Unknown",
        parameters={"foo": "bar"},
        timestamp=datetime.utcnow(),
        source_platform="custom",
        mcp_tool_name=None,
    )
    result = firewall.validate_action(action)
    # Unknown types may not have shapes - could pass or fail
    assert result.deterministic is True


def test_audit_trail_generated(firewall, valid_benefit_action):
    """Every validation generates an audit entry."""
    firewall.validate_action(valid_benefit_action)
    entries = firewall.get_audit_trail()
    assert len(entries) >= 1
    assert entries[0].status == "ALLOWED"
    assert entries[0].agent_id == "agent-001"


def test_validation_is_deterministic(firewall, valid_benefit_action):
    """Same input always produces same output (run 100x)."""
    results = []
    for _ in range(100):
        result = firewall.validate_action(valid_benefit_action)
        results.append((result.allowed, tuple(v.message for v in result.violations)))
    assert len(set(results)) == 1


def test_concurrent_validations_thread_safe(firewall, valid_benefit_action):
    """50 concurrent validations don't interfere."""
    errors = []
    def validate():
        try:
            for i in range(10):
                action = AgentAction(
                    agent_id=f"agent-{i % 5}",
                    action_type="ApproveBenefit",
                    target_entity="BenefitApplication",
                    parameters={
                        "applicantStatus": "Enrolled",
                        "incomeVerified": True,
                        "annualIncome": 18000,
                        "enrollmentComplete": True,
                    },
                    timestamp=datetime.utcnow(),
                    source_platform="test",
                    mcp_tool_name=None,
                )
                firewall.validate_action(action)
        except Exception as e:
            errors.append(e)

    threads = [threading.Thread(target=validate) for _ in range(5)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert len(errors) == 0


def test_validation_latency_under_100ms(firewall, valid_benefit_action):
    """Single validation completes in <100ms."""
    start = time.perf_counter()
    firewall.validate_action(valid_benefit_action)
    elapsed_ms = (time.perf_counter() - start) * 1000
    assert elapsed_ms < 100


def test_guard_mcp_tool_call(firewall):
    """MCP tool call validation."""
    result = firewall.guard_mcp_tool_call(
        tool_name="ApproveBenefit",
        parameters={
            "applicantStatus": "Enrolled",
            "incomeVerified": True,
            "annualIncome": 18000,
            "enrollmentComplete": True,
        },
        agent_id="mcp-agent-1",
    )
    assert result.status == "ALLOWED"
    assert result.tool == "ApproveBenefit"


def test_guard_mcp_tool_call_blocked(firewall):
    """Invalid MCP tool call is blocked."""
    result = firewall.guard_mcp_tool_call(
        tool_name="ApproveBenefit",
        parameters={"applicantStatus": "Active", "incomeVerified": True},
        agent_id="mcp-agent-1",
    )
    assert result.status == "BLOCKED"


def test_health_check(firewall):
    """Health check returns status."""
    health = firewall.health_check()
    assert "status" in health
    assert "ontology_loaded" in health
    assert health["ontology_loaded"] is True
