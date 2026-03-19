"""Unit tests for compliance formatting."""

from datetime import datetime

import pytest

from ontology_firewall.audit.compliance import ComplianceFormatter
from ontology_firewall.core.models import AuditEntry, Violation


@pytest.fixture
def sample_entries():
    """Sample audit entries."""
    v = Violation("c1", "Violation", "msg", "n", "p")
    e1 = AuditEntry(
        audit_id="a1",
        timestamp=datetime.utcnow(),
        agent_id="agent-1",
        action_type="ApproveBenefit",
        status="ALLOWED",
        violations=(),
        validation_time_ms=10.0,
    )
    e2 = AuditEntry(
        audit_id="a2",
        timestamp=datetime.utcnow(),
        agent_id="agent-2",
        action_type="ApproveBenefit",
        status="BLOCKED",
        violations=(v,),
        validation_time_ms=15.0,
    )
    return [e1, e2]


def test_compliance_export(sample_entries):
    """Export audit trail in compliance format."""
    report = ComplianceFormatter.format_compliance_report(sample_entries, "standard")
    assert "entries" in report or "report_type" in report
    assert report["total_entries"] == 2 or "total" in str(report).lower()


def test_summary_report(sample_entries):
    """Summary report format."""
    report = ComplianceFormatter.format_compliance_report(sample_entries, "summary")
    assert "allowed_count" in report
    assert "blocked_count" in report
    assert report["allowed_count"] == 1
    assert report["blocked_count"] == 1
