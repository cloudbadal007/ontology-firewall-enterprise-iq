# Ontology Firewall Architecture

## 1. System Overview

The ontology firewall is a deterministic semantic validation layer that sits between AI agents and their tool execution environment. It validates every agent action (tool calls, MCP requests, A2A messages) against OWL ontologies and SHACL constraints before allowing execution.

**Problem Solved:** LLMs reason probabilistically and can make "contextually insane" decisions—e.g., approving a benefit when the applicant status is "Active" (in-progress) instead of "Enrolled". Microsoft IQ and ServiceNow AI Gateway provide semantic understanding and connection governance, but neither validates the logical correctness of agent decisions at runtime. This tool fills that gap.

## 2. Design Principles

- **Determinism:** Every validation is reproducible; same input always produces same output.
- **Auditability:** Full immutable audit trail for every allow/block decision.
- **Platform Agnosticism:** Works with Microsoft IQ, ServiceNow, or any MCP-compatible agent.
- **Latency Target:** Sub-100ms validation for production use.
- **Thread Safety:** Concurrent validation from multiple agents without interference.

## 3. Component Architecture

| Module | Responsibility |
|--------|----------------|
| `firewall.py` | Main entry point; orchestrates validation, audit, health |
| `ontology_loader.py` | Loads and caches OWL ontologies with optional RDFS reasoning |
| `action_converter.py` | Converts AgentAction to RDF graph |
| `validator.py` | Runs SHACL validation via pyshacl |
| `shacl_engine.py` | SHACL constraint evaluation, violation extraction |
| `owl_reasoner.py` | OWL/RDFS reasoning (class hierarchy, domain/range) |
| `audit/trail.py` | Deterministic audit trail |
| `bridges/` | Platform adapters (MCP, Fabric IQ, ServiceNow, A2A) |

## 4. Data Flow

```
Agent proposes action
    → ActionConverter.to_rdf(action)
    → SHACLEngine.validate(data_graph, shapes_graph)
    → ValidationResult (allowed/violations)
    → AuditTrail.append() if audit_enabled
    → GuardResult returned to caller
```

## 5. Ontology Management

- **Loading:** Ontologies loaded from .ttl, .owl, .rdf via rdflib.
- **Caching:** In-memory cache with content hash for invalidation.
- **Reasoning:** Optional RDFS closure via owlrl.
- **Shapes:** SHACL shapes loaded separately and validated against data graphs.

## 6. Bridge Architecture

- **MCP Bridge:** Intercepts MCP tools/call; validates parameters; returns ALLOWED/BLOCKED.
- **Fabric IQ Bridge:** Maps Fabric IQ semantic models to OWL; syncs on startup.
- **ServiceNow Bridge:** Registers as MCP server; validates Control Tower actions.
- **A2A Bridge:** Validates agent-to-agent messages for semantic consistency.

## 7. MCP Server Mode

The firewall can run as a standalone MCP server:

```bash
ontology-firewall
```

Accepts JSON-RPC over stdio with `tools/call` method. Validates tool parameters and returns validation status.

## 8. Concurrency Model

- `OntologyLoader` and `SHACLEngine` use `threading.Lock` for cache access.
- `AuditTrail` uses `Lock` for append/get operations.
- Validation is stateless per-call; no shared mutable state between validations.

## 9. Audit Trail Design

- **Immutable:** AuditEntry is a frozen dataclass.
- **Bounded:** Configurable max entries (default 10,000).
- **Filterable:** By agent_id, last_n.
- **Export:** JSON and HTML via AuditReporter; compliance format via ComplianceFormatter.

## 10. Performance Targets

| Metric | Target |
|--------|--------|
| Single validation latency | < 100ms |
| Ontology load (cached) | < 10ms |
| Concurrent validations | 50+ agents |
| Audit append | < 1ms |
