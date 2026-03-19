"""
Standalone MCP server — Ontology firewall as MCP tool.

Exposes validation as an MCP server for integration with AI agent frameworks.
"""

import asyncio
import json
import os
from pathlib import Path


def create_firewall():
    """Create default firewall instance."""
    from ontology_firewall.core.firewall import OntologyFirewall
    base = Path(__file__).parent.parent.parent.parent
    ontology = os.getenv("ONTOLOGY_PATH", str(base / "ontologies/examples/benefits_eligibility.ttl"))
    shapes = os.getenv("SHAPES_PATH", str(base / "ontologies/shapes/benefits_shapes.ttl"))
    return OntologyFirewall(ontology_path=ontology, shapes_path=shapes)


def main():
    """CLI entry point for ontology-firewall MCP server."""
    import sys
    # Simple stdio-based MCP for demo - production would use proper MCP SDK
    firewall = create_firewall()
    print('{"jsonrpc":"2.0","result":{"protocolVersion":"2024-11-05"}}', flush=True)
    for line in sys.stdin:
        try:
            msg = json.loads(line.strip())
            method = msg.get("method", "")
            params = msg.get("params", {})
            if method == "tools/call":
                name = params.get("name", "validate")
                args = params.get("arguments", {})
                tool_name = args.get("tool_name", args.get("tool", "ApproveBenefit"))
                tool_params = args.get("parameters", args.get("params", {}))
                agent_id = args.get("agent_id", "unknown")
                result = firewall.guard_mcp_tool_call(
                    tool_name=tool_name,
                    parameters=tool_params,
                    agent_id=agent_id,
                )
                response = {
                    "jsonrpc": "2.0",
                    "id": msg.get("id"),
                    "result": {
                        "content": [{"type": "text", "text": json.dumps({
                            "status": result.status,
                            "allowed": result.validation.allowed,
                            "reasoning": result.validation.reasoning,
                        })}]
                    }
                }
                print(json.dumps(response), flush=True)
            else:
                print(json.dumps({"jsonrpc": "2.0", "id": msg.get("id"), "result": {}}), flush=True)
        except Exception as e:
            print(json.dumps({"jsonrpc": "2.0", "error": {"code": -32603, "message": str(e)}}), flush=True)


if __name__ == "__main__":
    main()
