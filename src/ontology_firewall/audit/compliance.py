"""
Compliance-ready audit formatting for the ontology firewall.

Formats audit trails for regulatory and compliance reporting.
"""

from datetime import datetime
from typing import Any

from ontology_firewall.core.models import AuditEntry
from ontology_firewall.utils.logging import get_logger

logger = get_logger(__name__)


class ComplianceFormatter:
    """Formats audit entries for compliance and regulatory reporting.

    Produces structured output suitable for SOX, GDPR, or internal audit.
    """

    @staticmethod
    def format_compliance_report(
        entries: list[AuditEntry],
        report_type: str = "standard",
    ) -> dict[str, Any]:
        """Format audit entries for compliance report.

        Args:
            entries: Audit entries to include.
            report_type: "standard", "blocked_only", or "summary".

        Returns:
            Dict with metadata and formatted entries.
        """
        if report_type == "blocked_only":
            entries = [e for e in entries if e.status == "BLOCKED"]
        elif report_type == "summary":
            allowed = sum(1 for e in entries if e.status == "ALLOWED")
            blocked = sum(1 for e in entries if e.status == "BLOCKED")
            return {
                "report_type": "summary",
                "generated_at": datetime.utcnow().isoformat() + "Z",
                "total_validations": len(entries),
                "allowed_count": allowed,
                "blocked_count": blocked,
                "deterministic": all(e.deterministic for e in entries),
            }

        return {
            "report_type": report_type,
            "generated_at": datetime.utcnow().isoformat() + "Z",
            "total_entries": len(entries),
            "entries": [
                {
                    "audit_id": e.audit_id,
                    "timestamp": e.timestamp.isoformat() + "Z",
                    "agent_id": e.agent_id,
                    "action_type": e.action_type,
                    "decision": e.status,
                    "violation_count": len(e.violations),
                    "validation_time_ms": e.validation_time_ms,
                    "audit_trail_hash": ComplianceFormatter._hash_entry(e),
                }
                for e in entries
            ],
        }

    @staticmethod
    def _hash_entry(entry: AuditEntry) -> str:
        """Generate deterministic hash for audit entry (tamper detection)."""
        import hashlib
        content = f"{entry.audit_id}|{entry.timestamp}|{entry.agent_id}|{entry.action_type}|{entry.status}|{len(entry.violations)}"
        return hashlib.sha256(content.encode()).hexdigest()[:16]
