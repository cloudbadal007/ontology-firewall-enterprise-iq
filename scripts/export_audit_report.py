#!/usr/bin/env python3
"""Export audit trail to HTML/JSON."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from ontology_firewall.core.firewall import OntologyFirewall
from ontology_firewall.audit.reporter import AuditReporter


def main():
    base = Path(__file__).parent.parent
    firewall = OntologyFirewall(
        ontology_path=base / "ontologies/examples/benefits_eligibility.ttl",
        shapes_path=base / "ontologies/shapes/benefits_shapes.ttl",
    )
    # Run a few validations to generate audit data
    firewall.guard_mcp_tool_call("ApproveBenefit", {"applicantStatus": "Enrolled", "incomeVerified": True}, "demo")
    firewall.guard_mcp_tool_call("ApproveBenefit", {"applicantStatus": "Active"}, "demo")
    entries = firewall.get_audit_trail()
    out = Path("audit_report.json")
    with open(out, "w") as f:
        json.dump(AuditReporter.to_json(entries), f, indent=2)
    print(f"Exported to {out}")
    html = AuditReporter.to_html(entries)
    Path("audit_report.html").write_text(html)
    print("Exported to audit_report.html")
    return 0


if __name__ == "__main__":
    sys.exit(main())
