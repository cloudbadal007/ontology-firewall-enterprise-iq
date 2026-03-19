"""Bridge modules for platform integration — MCP, Microsoft IQ, ServiceNow, A2A."""

from ontology_firewall.bridges.mcp_bridge import MCPBridge
from ontology_firewall.bridges.a2a_bridge import A2ABridge

__all__ = ["MCPBridge", "A2ABridge"]
