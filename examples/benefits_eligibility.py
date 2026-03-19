#!/usr/bin/env python3
"""Government benefits eligibility — The Medium article scenario."""

import sys
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from ontology_firewall.core.firewall import OntologyFirewall
from ontology_firewall.core.models import AgentAction


def main():
    base = Path(__file__).parent.parent
    firewall = OntologyFirewall(
        ontology_path=base / "ontologies/examples/benefits_eligibility.ttl",
        shapes_path=base / "ontologies/shapes/benefits_shapes.ttl",
    )
    # Contextually insane: approve when Active (in-progress)
    action = AgentAction(
        agent_id="copilot",
        action_type="ApproveBenefit",
        target_entity="BenefitApplication",
        parameters={
            "applicantStatus": "Active",
            "incomeVerified": True,
            "annualIncome": 18000,
            "enrollmentComplete": True,
        },
        timestamp=datetime.utcnow(),
        source_platform="microsoft_iq",
        mcp_tool_name=None,
    )
    result = firewall.validate_action(action)
    print("BLOCKED" if not result.allowed else "ALLOWED")
    for v in result.violations:
        print(f"  {v.message}")


if __name__ == "__main__":
    main()
