# Microsoft IQ Integration Guide

## Overview

The ontology firewall integrates with the Microsoft IQ stack (Work IQ, Foundry IQ, Fabric IQ) by validating agent actions against ontologies that can be synced from Fabric IQ semantic models.

## Where the Firewall Sits

```
Work IQ → Foundry IQ → Fabric IQ → [ONTOLOGY FIREWALL] → OneLake / Power BI
```

## Fabric IQ Semantic Models

Fabric IQ semantic models (Power BI) define entities, measures, and relationships. These map to OWL classes and properties:

- **Entity** → OWL Class
- **Column** → OWL DatatypeProperty
- **Relationship** → OWL ObjectProperty

## Syncing Ontology from Fabric IQ

Use the Fabric IQ bridge to sync:

```python
from ontology_firewall.bridges.fabric_iq_bridge import FabricIQBridge

bridge = FabricIQBridge(firewall, use_mock=False)
bridge.sync_ontology()
```

## Copilot Studio Integration

Add the firewall as a pre-execution step in your agent flow. Call the REST API or MCP server before executing tool calls.

## Mock Mode

For local development without Azure access, use `use_mock=True`:

```python
bridge = FabricIQBridge(firewall, use_mock=True)
```
