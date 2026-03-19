"""
Validation report generator for the ontology firewall.

Exports audit trails to JSON and HTML formats.
"""

from datetime import datetime
from typing import Any

from ontology_firewall.core.models import AuditEntry, Violation
from ontology_firewall.utils.logging import get_logger

logger = get_logger(__name__)


class AuditReporter:
    """Generates validation reports from audit trail entries."""

    @staticmethod
    def to_json(entries: list[AuditEntry]) -> list[dict[str, Any]]:
        """Export audit entries to JSON-serializable dicts.

        Args:
            entries: Audit entries to export.

        Returns:
            List of dicts suitable for json.dumps.
        """
        return [
            {
                "audit_id": e.audit_id,
                "timestamp": e.timestamp.isoformat(),
                "agent_id": e.agent_id,
                "action_type": e.action_type,
                "status": e.status,
                "violations": [
                    {
                        "constraint_name": v.constraint_name,
                        "severity": v.severity,
                        "message": v.message,
                        "focus_node": v.focus_node,
                        "result_path": v.result_path,
                        "expected_value": v.expected_value,
                        "actual_value": v.actual_value,
                    }
                    for v in e.violations
                ],
                "validation_time_ms": e.validation_time_ms,
                "deterministic": e.deterministic,
            }
            for e in entries
        ]

    @staticmethod
    def to_html(entries: list[AuditEntry], title: str = "Ontology Firewall Audit Report") -> str:
        """Export audit entries to HTML report.

        Args:
            entries: Audit entries to export.
            title: Report title.

        Returns:
            HTML string.
        """
        rows = []
        for e in entries:
            status_class = "allowed" if e.status == "ALLOWED" else "blocked"
            violations_html = ""
            if e.violations:
                violations_html = "<ul>"
                for v in e.violations:
                    violations_html += f"<li><strong>{v.constraint_name}</strong>: {v.message}</li>"
                violations_html += "</ul>"
            else:
                violations_html = "<em>None</em>"

            rows.append(
                f"""
                <tr>
                    <td>{e.audit_id}</td>
                    <td>{e.timestamp.isoformat()}</td>
                    <td>{e.agent_id}</td>
                    <td>{e.action_type}</td>
                    <td class="{status_class}">{e.status}</td>
                    <td>{violations_html}</td>
                    <td>{e.validation_time_ms:.2f} ms</td>
                </tr>
                """
            )

        table_rows = "\n".join(rows)

        return f"""
<!DOCTYPE html>
<html>
<head>
    <title>{title}</title>
    <style>
        body {{ font-family: system-ui, sans-serif; margin: 2rem; }}
        table {{ border-collapse: collapse; width: 100%; }}
        th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
        th {{ background: #333; color: white; }}
        .allowed {{ color: green; font-weight: bold; }}
        .blocked {{ color: red; font-weight: bold; }}
    </style>
</head>
<body>
    <h1>{title}</h1>
    <p>Generated: {datetime.utcnow().isoformat()}Z</p>
    <table>
        <thead>
            <tr>
                <th>Audit ID</th>
                <th>Timestamp</th>
                <th>Agent ID</th>
                <th>Action Type</th>
                <th>Status</th>
                <th>Violations</th>
                <th>Validation Time</th>
            </tr>
        </thead>
        <tbody>
            {table_rows}
        </tbody>
    </table>
</body>
</html>
"""
