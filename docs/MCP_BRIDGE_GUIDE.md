# MCP Bridge Guide — Deploy as MCP Server Middleware

## Overview

The ontology firewall can run as MCP middleware, intercepting tool calls before they reach the actual tool implementation.

## Deployment Options

### 1. Standalone MCP Server

```bash
ontology-firewall
```

Accepts JSON-RPC over stdio. Implements `tools/call` with validation.

### 2. Python Integration

```python
from ontology_firewall.bridges.mcp_bridge import MCPBridge
from ontology_firewall.core.firewall import OntologyFirewall

firewall = OntologyFirewall(ontology_path="...", shapes_path="...")
bridge = MCPBridge(firewall)

result = bridge.guard_tool_call(
    tool_name="ApproveBenefit",
    parameters={"applicantStatus": "Enrolled", ...},
    agent_id="mcp-client",
)
if result["status"] == "ALLOWED":
    # Proceed with actual tool execution
    ...
```

### 3. FastAPI REST

```bash
uvicorn ontology_firewall.server.api:create_app --factory
```

Endpoints: `POST /validate`, `GET /health`, `GET /audit`.

## Middleware Pattern

1. Agent requests tool call.
2. MCP middleware intercepts.
3. Firewall validates.
4. If ALLOWED → forward to tool. If BLOCKED → return error.
