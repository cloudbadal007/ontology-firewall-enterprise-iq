"""Server modules — MCP server and FastAPI REST interface."""

from ontology_firewall.server.mcp_server import main as run_mcp_server
from ontology_firewall.server.api import create_app

__all__ = ["run_mcp_server", "create_app"]
