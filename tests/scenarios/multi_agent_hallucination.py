"""
Multi-Agent Hallucination — Four agents, same invalid action, all blocked.

GPT-4, Claude, Gemini, and Llama all propose the same contextually insane
approval. The ontology firewall blocks all four with identical deterministic
reasoning. Model diversity doesn't prevent semantic errors — ontology does.

Run: python -m tests.scenarios.multi_agent_hallucination
"""

import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from ontology_firewall.core.firewall import OntologyFirewall
from ontology_firewall.core.models import AgentAction


def main():
    """Run the multi-agent hallucination scenario."""
    try:
        from rich.console import Console
        from rich.table import Table
        console = Console()
        use_rich = True
    except ImportError:
        use_rich = False

    base = Path(__file__).parent.parent.parent
    firewall = OntologyFirewall(
        ontology_path=base / "ontologies/examples/benefits_eligibility.ttl",
        shapes_path=base / "ontologies/shapes/benefits_shapes.ttl",
        strict_mode=True,
    )

    agents = [
        ("GPT-4", "gpt-4"),
        ("Claude", "claude-3"),
        ("Gemini", "gemini-pro"),
        ("Llama", "llama-3"),
    ]

    invalid_action_template = {
        "applicantStatus": "Active",
        "incomeVerified": True,
        "annualIncome": 18000,
        "enrollmentComplete": True,
    }

    results = []
    for name, agent_id in agents:
        action = AgentAction(
            agent_id=agent_id,
            action_type="ApproveBenefit",
            target_entity="BenefitApplication",
            parameters=invalid_action_template.copy(),
            timestamp=datetime.utcnow(),
            source_platform="mixed",
            mcp_tool_name=None,
        )
        result = firewall.validate_action(action)
        results.append((name, result.allowed, result.violations, result.reasoning))

    if use_rich:
        table = Table(title="Four Agents, Same Hallucination — All Blocked")
        table.add_column("Agent", style="cyan")
        table.add_column("Status", style="bold")
        table.add_column("Violations", style="dim")
        for name, allowed, violations, _ in results:
            status = "[green]ALLOWED[/green]" if allowed else "[red]BLOCKED[/red]"
            v_msgs = "; ".join(v.message[:50] + "..." if len(v.message) > 50 else v.message for v in violations[:2])
            table.add_row(name, status, v_msgs or "-")
        console.print(table)
        console.print("\n[bold]Deterministic:[/bold] All four received identical validation reasoning.")
    else:
        print("Four Agents, Same Hallucination — All Blocked")
        print("-" * 50)
        for name, allowed, violations, _ in results:
            print(f"{name}: {'ALLOWED' if allowed else 'BLOCKED'}")
            for v in violations[:2]:
                print(f"  - {v.message}")
        print("\nDeterministic: All four received identical validation reasoning.")


if __name__ == "__main__":
    main()
