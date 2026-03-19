"""Unit tests for audit trail."""

import pytest

from ontology_firewall.audit.trail import AuditTrail
from ontology_firewall.core.models import AuditEntry, ValidationResult, Violation


def test_audit_entry_created_on_allow():
    """ALLOWED actions generate audit entries."""
    trail = AuditTrail(max_entries=100)
    validation = ValidationResult(allowed=True, violations=[], reasoning="OK")
    entry = trail.append("audit-1", "agent-1", "ApproveBenefit", "ALLOWED", validation)
    assert entry.status == "ALLOWED"
    entries = trail.get_entries()
    assert len(entries) == 1


def test_audit_entry_created_on_block():
    """BLOCKED actions generate audit entries."""
    trail = AuditTrail(max_entries=100)
    v = Violation("c1", "Violation", "msg", "node", "path")
    validation = ValidationResult(allowed=False, violations=[v], reasoning="Blocked")
    entry = trail.append("audit-2", "agent-1", "ApproveBenefit", "BLOCKED", validation)
    assert entry.status == "BLOCKED"
    assert len(entry.violations) == 1


def test_audit_filtering_by_agent():
    """Filter audit trail by agent_id."""
    trail = AuditTrail(max_entries=100)
    validation = ValidationResult(allowed=True, violations=[])
    trail.append("a1", "agent-A", "Action1", "ALLOWED", validation)
    trail.append("a2", "agent-B", "Action2", "ALLOWED", validation)
    trail.append("a3", "agent-A", "Action3", "ALLOWED", validation)
    entries_a = trail.get_entries(agent_id="agent-A")
    assert len(entries_a) == 2


def test_audit_immutability():
    """Audit entries cannot be modified after creation (frozen dataclass)."""
    trail = AuditTrail(max_entries=100)
    validation = ValidationResult(allowed=True, violations=[])
    entry = trail.append("a1", "agent-1", "Action", "ALLOWED", validation)
    import dataclasses
    assert dataclasses.is_dataclass(entry)
    try:
        entry.status = "BLOCKED"
        assert False, "Expected FrozenInstanceError"
    except dataclasses.FrozenInstanceError:
        pass
