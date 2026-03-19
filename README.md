# Ontology Firewall for Enterprise IQ

> Deterministic semantic validation for AI agents — the missing layer between Microsoft IQ, ServiceNow AI Control Tower, and production.

**LLMs reason probabilistically. Ontologies validate deterministically. This tool wires them together.**

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: Apache 2.0](https://img.shields.io/badge/License-Apache%202.0-green.svg)](https://opensource.org/licenses/Apache-2.0)
[![Tests](https://img.shields.io/badge/tests-67%20passed-brightgreen.svg)](https://github.com/cloudbadal007/ontology-firewall-enterprise-iq/actions)
[![Code style: ruff](https://img.shields.io/badge/code%20style-ruff-000000.svg)](https://github.com/astral-sh/ruff)

## Star & Sponsorship

If this project helps you build safer, more reliable AI agents in production, please consider:

- **Giving a Star** — Click the star on GitHub to show support and help others discover this tool
- **Sponsoring** — Support ongoing development via [GitHub Sponsors](https://github.com/sponsors/cloudbadal007) or [Buy Me a Coffee](https://www.buymeacoffee.com/cloudpankaj)

Your support helps maintain this open-source project and fund further research in deterministic AI validation. See [SPONSORSHIP.md](docs/SPONSORSHIP.md) for more ways to contribute.

## The Problem

Four AI agents—GPT-4, Claude, Gemini, and Llama—all propose the same action: approve a government benefit when the applicant's status is "Active". The agent interprets "Active" as "in the system." But in the ontology, **Active means in-progress, not enrolled**. Only "Enrolled" or "Renewed" can be approved. All four models make the same semantic error.

Microsoft IQ describes semantics. ServiceNow AI Gateway governs connections. **Neither validates the logical correctness of agent decisions at runtime.** This tool does.

## Quick Start (5 Minutes)

```bash
pip install -e .
```

```python
from ontology_firewall import OntologyFirewall
from ontology_firewall.core.models import AgentAction
from datetime import datetime

firewall = OntologyFirewall(
    ontology_path="ontologies/examples/benefits_eligibility.ttl",
    shapes_path="ontologies/shapes/benefits_shapes.ttl",
)

# Valid action
result = firewall.guard_mcp_tool_call(
    tool_name="ApproveBenefit",
    parameters={
        "applicantStatus": "Enrolled",
        "incomeVerified": True,
        "annualIncome": 18000,
        "enrollmentComplete": True,
    },
    agent_id="agent-1",
)
print(result.status)  # ALLOWED

# Invalid action (contextually insane)
result = firewall.guard_mcp_tool_call(
    tool_name="ApproveBenefit",
    parameters={"applicantStatus": "Active"},  # Active = in-progress!
    agent_id="agent-1",
)
print(result.status)  # BLOCKED
```

## How It Works

```
Agent → Ontology Firewall → SHACL Validation → ALLOWED/BLOCKED → MCP Tool Execution
```

1. Agent proposes an action (e.g., MCP tool call)
2. Firewall converts it to RDF
3. SHACL validates against your ontology and shapes
4. Deterministic result: ALLOWED or BLOCKED with full reasoning
5. Audit trail records every decision

## Key Features

- **Deterministic Validation** — Every check is reproducible, auditable, non-probabilistic
- **Platform Agnostic** — Works with Microsoft IQ, ServiceNow, any MCP-compatible agent
- **Production-Grade** — Sub-100ms validation, thread-safe, concurrent agent support
- **Compliance-Ready** — Full audit trail for every allow/block decision
- **MCP Native** — Deploy as MCP server middleware or standalone API
- **OWL + SHACL** — Industry-standard semantic web technologies

## Architecture

### Where the Ontology Firewall Sits

**Microsoft IQ Stack:**  
Work IQ → Foundry IQ → Fabric IQ → **Ontology Firewall** → OneLake

**ServiceNow Stack:**  
AI Control Tower → AI Gateway → **Ontology Firewall** → Now Platform → CMDB

## Examples

### 1. Government Benefits Eligibility (The "Contextually Insane" Agent)

```python
# Agent tries to approve when status="Active" (in-progress)
result = firewall.guard_mcp_tool_call(
    tool_name="ApproveBenefit",
    parameters={"applicantStatus": "Active", "incomeVerified": True},
    agent_id="copilot",
)
# BLOCKED: Status must be Enrolled or Renewed
```

### 2. Enterprise Procurement Guard

```python
result = firewall.guard_mcp_tool_call(
    tool_name="SubmitPurchaseOrder",
    parameters={"orderAmount": 5000, "vendorStatus": "Active"},
    agent_id="procurement-agent",
)
```

### 3. Customer Refund Validation

```python
result = firewall.guard_mcp_tool_call(
    tool_name="ProcessRefund",
    parameters={"refundAmount": 50, "customerTier": "Silver"},
    agent_id="refund-agent",
)
```

### 4. MCP Middleware Deployment

```python
from ontology_firewall.bridges.mcp_bridge import MCPBridge
bridge = MCPBridge(firewall)
result = bridge.guard_tool_call("ApproveBenefit", params, agent_id)
if result["status"] == "ALLOWED":
    # Execute actual tool
```

## Platform Integration Guides

- [Microsoft IQ Integration](docs/MICROSOFT_IQ_INTEGRATION.md) — Fabric IQ, Foundry IQ, Work IQ
- [ServiceNow Integration](docs/SERVICENOW_INTEGRATION.md) — AI Control Tower, AI Gateway, A2A
- [MCP Bridge Guide](docs/MCP_BRIDGE_GUIDE.md) — Deploy as MCP server middleware

## Running Tests

```bash
pip install -e ".[dev]"
pytest tests/ -v --cov=src/ontology_firewall
make test
```

```bash
# Scenario demos
python -m tests.scenarios.contextually_insane_agent
python -m tests.scenarios.multi_agent_hallucination
```

## Demo

```bash
python scripts/demo.py
```

Interactive colored terminal demo of the contextually insane agent scenario.

## Related Articles

- [Microsoft IQ vs. ServiceNow AI Agents: The $50B Battle for Enterprise Intelligence](https://medium.com/@cloudpankaj) *(Medium article)*
- [I Built an Ontology Firewall for Microsoft Copilot in 48 Hours](https://medium.com/towards-artificial-intelligence/i-built-an-ontology-firewall-for-microsoft-copilot-in-48-hours-heres-the-production-code-d1be1a4639e0)
- [The Ontology Firewall: Why Enterprise AI Agents Are Failing in Production](https://medium.com/towards-artificial-intelligence/the-ontology-firewall-why-enterprise-ai-agents-are-failing-in-production-and-the-architecture-7d4a13bbfaaf)
- [MCP + A2A + OWL Ontology: The Agentic Mesh](https://medium.com/@cloudpankaj/mcp-a2a-owl-ontology-i-built-the-agentic-mesh-your-enterprise-agents-are-missing-84ec0487ddd4)
- [Enterprise AI Ontology Roadmap — 30+ Articles](https://medium.com/@cloudpankaj/the-enterprise-ai-ontology-roadmap-30-articles-4-learning-tracks-and-where-to-start-22efc17bb026)

## Related Repositories

- [ontoguard-ai](https://github.com/cloudbadal007/ontoguard-ai) — The original ontology firewall for AI agents
- [universal-agent-connector](https://github.com/cloudbadal007/universal-agent-connector) — MCP + Ontology infrastructure
- [ontology-mcp-self-healing](https://github.com/cloudbadal007/ontology-mcp-self-healing) — Self-healing multi-agent MCP system

## Contributing

See [CONTRIBUTING.md](docs/CONTRIBUTING.md)

## License

Apache 2.0 — See [LICENSE](LICENSE)

## Author

**Pankaj Kumar** — Enterprise AI Architect | Ontology & MCP | Agentic AI  
- Medium: [@cloudpankaj](https://medium.com/@cloudpankaj)  
- GitHub: [cloudbadal007](https://github.com/cloudbadal007)  
- LinkedIn: [cloudpankaj](https://www.linkedin.com/in/cloudpankaj)  
- X: [@CloudyPankaj](https://twitter.com/CloudyPankaj)
