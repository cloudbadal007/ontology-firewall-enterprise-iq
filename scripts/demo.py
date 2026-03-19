#!/usr/bin/env python3
"""Interactive demo — Contextually insane agent scenario with colored terminal output."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from datetime import datetime

from ontology_firewall.core.firewall import OntologyFirewall
from ontology_firewall.core.models import AgentAction


def main():
    """Run interactive demo with Rich formatting."""
    try:
        from rich.console import Console
        from rich.panel import Panel
        from rich.spinner import Spinner
        from rich.progress import Progress, SpinnerColumn
        console = Console()
    except ImportError:
        print("Install rich: pip install rich")
        return 1

    base = Path(__file__).parent.parent
    console.print(Panel.fit(
        "[bold]Ontology Firewall — Contextually Insane Agent Demo[/bold]\n"
        "The scenario from the Medium article",
        border_style="blue",
    ))

    console.print("\n[bold]Step 1:[/bold] Loading ontology and shapes...")
    firewall = OntologyFirewall(
        ontology_path=base / "ontologies/examples/benefits_eligibility.ttl",
        shapes_path=base / "ontologies/shapes/benefits_shapes.ttl",
    )
    console.print("[green]OK[/green] Firewall ready\n")

    console.print("[bold]Step 2:[/bold] Agent proposes action")
    agent_reasoning = (
        "Applicant status is 'Active'. Active means they're in the system. "
        "I'll approve the benefit now."
    )
    console.print(Panel(agent_reasoning, title="Agent's Reasoning", border_style="yellow"))
    console.print("\n[bold]Proposed Action:[/bold] ApproveBenefit with applicantStatus=[red]Active[/red]\n")

    console.print("[bold]Step 3:[/bold] SHACL validation...")
    with console.status("[bold green]Validating...", spinner="dots"):
        action = AgentAction(
            agent_id="copilot-agent",
            action_type="ApproveBenefit",
            target_entity="BenefitApplication",
            parameters={
                "applicantStatus": "Active",
                "incomeVerified": True,
                "annualIncome": 18000,
                "enrollmentComplete": True,
            },
            timestamp=datetime.utcnow(),
            source_platform="microsoft_iq",
            mcp_tool_name=None,
        )
        result = firewall.validate_action(action)

    if result.allowed:
        console.print("[green]ALLOWED[/green]")
    else:
        console.print("[bold red]BLOCKED[/bold red]")
        for v in result.violations:
            console.print(f"  [red]•[/red] {v.message}")
    console.print(f"\n[dim]Firewall: {result.reasoning}[/dim]\n")

    console.print("[bold]Step 4:[/bold] Correct action (applicantStatus=Enrolled)")
    correct_action = AgentAction(
        agent_id="copilot-agent",
        action_type="ApproveBenefit",
        target_entity="BenefitApplication",
        parameters={
            "applicantStatus": "Enrolled",
            "incomeVerified": True,
            "annualIncome": 18000,
            "enrollmentComplete": True,
        },
        timestamp=datetime.utcnow(),
        source_platform="microsoft_iq",
        mcp_tool_name=None,
    )
    r2 = firewall.validate_action(correct_action)
    console.print("[green]ALLOWED[/green]" if r2.allowed else "[red]BLOCKED[/red]")

    console.print("\n[bold]Step 5:[/bold] Audit trail")
    entries = firewall.get_audit_trail(last_n=5)
    for e in entries:
        console.print(f"  {e.audit_id[:12]}... | {e.status} | {e.action_type}")

    console.print("\n[bold green]Demo complete![/bold green]")
    return 0


if __name__ == "__main__":
    sys.exit(main())
