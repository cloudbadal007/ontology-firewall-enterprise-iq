"""
FastAPI REST interface for the ontology firewall.

Provides /validate and /health endpoints for integration.
"""

from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from ontology_firewall.core.firewall import OntologyFirewall


def create_app(
    ontology_path: str | Path | None = None,
    shapes_path: str | Path | None = None,
) -> FastAPI:
    """Create FastAPI application with ontology firewall.

    Args:
        ontology_path: Path to ontology (default: benefits).
        shapes_path: Path to SHACL shapes (default: benefits).

    Returns:
        Configured FastAPI app.
    """
    base = Path(__file__).parent.parent.parent.parent
    ontology_path = ontology_path or base / "ontologies/examples/benefits_eligibility.ttl"
    shapes_path = shapes_path or base / "ontologies/shapes/benefits_shapes.ttl"

    firewall = OntologyFirewall(
        ontology_path=ontology_path,
        shapes_path=shapes_path,
    )

    app = FastAPI(
        title="Ontology Firewall API",
        description="Deterministic semantic validation for AI agents",
        version="0.1.0",
    )

    class ValidateRequest(BaseModel):
        tool_name: str
        parameters: dict[str, Any] = {}
        agent_id: str = "unknown"

    class ValidateResponse(BaseModel):
        status: str
        allowed: bool
        reasoning: str
        violations: list[dict]
        audit_id: str

    @app.post("/validate", response_model=ValidateResponse)
    def validate_action(req: ValidateRequest):
        """Validate an agent action (MCP tool call)."""
        result = firewall.guard_mcp_tool_call(
            tool_name=req.tool_name,
            parameters=req.parameters,
            agent_id=req.agent_id,
        )
        return ValidateResponse(
            status=result.status,
            allowed=result.validation.allowed,
            reasoning=result.validation.reasoning,
            violations=[
                {"constraint": v.constraint_name, "message": v.message, "severity": v.severity}
                for v in result.validation.violations
            ],
            audit_id=result.audit_id,
        )

    @app.get("/health")
    def health():
        """Firewall health check."""
        return firewall.health_check()

    @app.get("/audit")
    def get_audit(agent_id: str | None = None, last_n: int = 100):
        """Get audit trail."""
        entries = firewall.get_audit_trail(agent_id=agent_id, last_n=last_n)
        return [{"audit_id": e.audit_id, "timestamp": e.timestamp.isoformat(), "agent_id": e.agent_id, "action_type": e.action_type, "status": e.status} for e in entries]

    return app


# For uvicorn ontology_firewall.server.api:app (without --factory)
app = create_app()
