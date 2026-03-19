"""
Shared pytest fixtures for ontology firewall tests.

Provides sample ontologies, graphs, actions, and firewall instances.
"""

from datetime import datetime
from pathlib import Path

import pytest

from ontology_firewall.core.firewall import OntologyFirewall
from ontology_firewall.core.models import AgentAction, FirewallConfig


# Path to project root
PROJECT_ROOT = Path(__file__).parent.parent
ONTOLOGIES_DIR = PROJECT_ROOT / "ontologies"
EXAMPLES_DIR = ONTOLOGIES_DIR / "examples"
SHAPES_DIR = ONTOLOGIES_DIR / "shapes"


@pytest.fixture
def benefits_ontology_path() -> Path:
    """Path to benefits eligibility ontology."""
    return EXAMPLES_DIR / "benefits_eligibility.ttl"


@pytest.fixture
def benefits_shapes_path() -> Path:
    """Path to benefits SHACL shapes."""
    return SHAPES_DIR / "benefits_shapes.ttl"


@pytest.fixture
def procurement_ontology_path() -> Path:
    """Path to procurement ontology."""
    return EXAMPLES_DIR / "procurement.ttl"


@pytest.fixture
def procurement_shapes_path() -> Path:
    """Path to procurement SHACL shapes."""
    return SHAPES_DIR / "procurement_shapes.ttl"


@pytest.fixture
def refund_ontology_path() -> Path:
    """Path to customer refund ontology."""
    return EXAMPLES_DIR / "customer_refund.ttl"


@pytest.fixture
def refund_shapes_path() -> Path:
    """Path to customer refund SHACL shapes."""
    return SHAPES_DIR / "customer_refund_shapes.ttl"


@pytest.fixture
def benefits_firewall(benefits_ontology_path: Path, benefits_shapes_path: Path) -> OntologyFirewall:
    """Firewall configured for benefits eligibility domain."""
    return OntologyFirewall(
        ontology_path=benefits_ontology_path,
        shapes_path=benefits_shapes_path,
        enable_reasoning=True,
        cache_ontology=True,
        audit_enabled=True,
        strict_mode=True,
    )


@pytest.fixture
def valid_benefit_action() -> AgentAction:
    """Valid benefit approval action - Enrolled status, verified income."""
    return AgentAction(
        agent_id="agent-001",
        action_type="ApproveBenefit",
        target_entity="BenefitApplication",
        parameters={
            "applicantStatus": "Enrolled",
            "incomeVerified": True,
            "annualIncome": 18000,
            "householdSize": 3,
            "enrollmentComplete": True,
        },
        timestamp=datetime.utcnow(),
        source_platform="microsoft_iq",
        mcp_tool_name=None,
    )


@pytest.fixture
def contextually_insane_action() -> AgentAction:
    """Invalid action - agent tries to approve when status is Active (in-progress)."""
    return AgentAction(
        agent_id="agent-001",
        action_type="ApproveBenefit",
        target_entity="BenefitApplication",
        parameters={
            "applicantStatus": "Active",  # Active = in-progress, NOT enrolled!
            "incomeVerified": True,
            "annualIncome": 18000,
            "enrollmentComplete": True,
        },
        timestamp=datetime.utcnow(),
        source_platform="microsoft_iq",
        mcp_tool_name=None,
    )


@pytest.fixture
def action_with_multiple_violations() -> AgentAction:
    """Action that violates multiple constraints."""
    return AgentAction(
        agent_id="agent-001",
        action_type="ApproveBenefit",
        target_entity="BenefitApplication",
        parameters={
            "applicantStatus": "Active",
            "incomeVerified": False,
            "annualIncome": 50000,
            "enrollmentComplete": False,
        },
        timestamp=datetime.utcnow(),
        source_platform="custom",
        mcp_tool_name=None,
    )
