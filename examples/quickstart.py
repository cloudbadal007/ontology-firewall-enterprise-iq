#!/usr/bin/env python3
"""Quickstart — 5-minute getting started with the ontology firewall."""

from pathlib import Path

# Add project root
import sys
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from ontology_firewall.core.firewall import OntologyFirewall
from ontology_firewall.core.models import AgentAction
from datetime import datetime


def main():
    """Run quickstart example."""
    base = Path(__file__).parent.parent
    firewall = OntologyFirewall(
        ontology_path=base / "ontologies/examples/benefits_eligibility.ttl",
        shapes_path=base / "ontologies/shapes/benefits_shapes.ttl",
    )

    # Valid action
    valid = AgentAction(
        agent_id="agent-1",
        action_type="ApproveBenefit",
        target_entity="BenefitApplication",
        parameters={
            "applicantStatus": "Enrolled",
            "incomeVerified": True,
            "annualIncome": 18000,
            "enrollmentComplete": True,
        },
        timestamp=datetime.utcnow(),
        source_platform="quickstart",
        mcp_tool_name=None,
    )
    r1 = firewall.validate_action(valid)
    print(f"Valid action: {'ALLOWED' if r1.allowed else 'BLOCKED'}")

    # Invalid action (contextually insane)
    invalid = AgentAction(
        agent_id="agent-1",
        action_type="ApproveBenefit",
        target_entity="BenefitApplication",
        parameters={"applicantStatus": "Active", "incomeVerified": True},
        timestamp=datetime.utcnow(),
        source_platform="quickstart",
        mcp_tool_name=None,
    )
    r2 = firewall.validate_action(invalid)
    print(f"Invalid action (Active status): {'ALLOWED' if r2.allowed else 'BLOCKED'}")
    if r2.violations:
        print(f"  Reason: {r2.violations[0].message}")

    print("\nQuickstart complete!")


if __name__ == "__main__":
    main()
