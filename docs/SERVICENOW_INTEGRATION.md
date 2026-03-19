# ServiceNow AI Gateway Integration Guide

## Overview

Register the ontology firewall as an MCP server in ServiceNow AI Gateway. AI Control Tower routes agent actions through the firewall for semantic validation before execution.

## Architecture

```
AI Control Tower → AI Gateway → [ONTOLOGY FIREWALL] → Now Platform → CMDB
```

## Registering as MCP Server

1. Deploy the ontology firewall as an MCP-compatible service.
2. Configure AI Gateway to route tool calls through the firewall.
3. The firewall validates and returns ALLOWED or BLOCKED.

## A2A Protocol

For agent-to-agent validation, use the A2A bridge:

```python
from ontology_firewall.bridges.a2a_bridge import A2ABridge

bridge = A2ABridge(firewall)
result = bridge.validate_message(source_agent, target_agent, message)
```

## CMDB Entity Mapping

Map ServiceNow CMDB classes to OWL classes in your ontology. The firewall validates that agent actions reference valid entity types.

## Mock Mode

Use `use_mock=True` for local testing without ServiceNow:

```python
bridge = ServiceNowBridge(firewall, use_mock=True)
```
