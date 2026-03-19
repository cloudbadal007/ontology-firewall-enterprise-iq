"""
Deterministic audit trail generation for the ontology firewall.

Every validation produces an immutable audit entry for compliance.
"""

import uuid
from collections import deque
from dataclasses import dataclass, field
from datetime import datetime
from threading import Lock

from ontology_firewall.core.models import AuditEntry, ValidationResult, Violation
from ontology_firewall.utils.logging import get_logger

logger = get_logger(__name__)


@dataclass
class AuditTrail:
    """Thread-safe audit trail for validation decisions.

    Maintains a bounded in-memory log of audit entries.
    Supports filtering by agent and retrieval for compliance export.
    """

    def __init__(self, max_entries: int = 10000) -> None:
        """Initialize the audit trail.

        Args:
            max_entries: Maximum entries to retain in memory.
        """
        self._entries: deque[AuditEntry] = deque(maxlen=max_entries)
        self._lock = Lock()
        self._max_entries = max_entries

    def append(
        self,
        audit_id: str,
        agent_id: str,
        action_type: str,
        status: str,
        validation: ValidationResult,
    ) -> AuditEntry:
        """Append a new audit entry (immutable after creation).

        Args:
            audit_id: Unique identifier.
            agent_id: Agent that proposed the action.
            action_type: Type of action.
            status: "ALLOWED" or "BLOCKED".
            validation: The validation result.

        Returns:
            The created AuditEntry (frozen).
        """
        entry = AuditEntry(
            audit_id=audit_id,
            timestamp=datetime.utcnow(),
            agent_id=agent_id,
            action_type=action_type,
            status=status,
            violations=tuple(validation.violations),
            validation_time_ms=validation.validation_time_ms,
            deterministic=validation.deterministic,
        )
        with self._lock:
            self._entries.append(entry)
        logger.debug("audit_entry_created", audit_id=audit_id, status=status)
        return entry

    def get_entries(
        self,
        agent_id: str | None = None,
        last_n: int = 100,
    ) -> list[AuditEntry]:
        """Retrieve audit entries, optionally filtered by agent.

        Args:
            agent_id: Filter by agent (None = all).
            last_n: Maximum number of recent entries to return.

        Returns:
            List of AuditEntry (most recent first).
        """
        with self._lock:
            entries = list(self._entries)

        if agent_id:
            entries = [e for e in entries if e.agent_id == agent_id]

        # Most recent first
        entries.reverse()
        return entries[:last_n]

    def generate_audit_id(self) -> str:
        """Generate a unique audit ID."""
        return f"audit_{uuid.uuid4().hex[:12]}"
