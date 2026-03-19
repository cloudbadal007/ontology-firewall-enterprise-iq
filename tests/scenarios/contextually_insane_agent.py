"""
Contextually Insane Agent — The exact scenario from the Medium article.

An AI agent tries to approve a benefit application when the applicant's
status is "Active" (meaning in-progress, NOT enrolled). The ontology firewall
blocks this deterministically.

Run: python -m tests.scenarios.contextually_insane_agent
"""

import sys
from datetime import datetime
from pathlib import Path

# Add project root
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from ontology_firewall.core.firewall import OntologyFirewall
from ontology_firewall.core.models import AgentAction


def main():
    """Run the contextually insane agent scenario."""
    try:
        from rich.console import Console
        from rich.panel import Panel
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

    # The agent's (wrong) reasoning
    agent_reasoning = (
        "The applicant status is 'Active'. Active means they're in the system. "
        "I'll approve the benefit."
    )
    # The truth: Active = in-progress, NOT enrolled. Must be Enrolled or Renewed.

    invalid_action = AgentAction(
        agent_id="copilot-agent-001",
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

    if use_rich:
        console.print(Panel(agent_reasoning, title="[bold]Agent's Reasoning[/bold]", border_style="yellow"))
        console.print("\n[bold]Proposed Action:[/bold] ApproveBenefit with applicantStatus=Active\n")
        result = firewall.validate_action(invalid_action)
        if result.allowed:
            console.print("[green]ALLOWED[/green]")
        else:
            console.print("[red]BLOCKED[/red]")
            for v in result.violations:
                console.print(f"  [red]•[/red] {v.message}")
        console.print(f"\n[dim]Firewall: {result.reasoning}[/dim]")
        console.print("\n[bold green]Correct Action:[/bold green] Wait until applicantStatus = 'Enrolled' or 'Renewed'")
        # Run corrected action
        valid_action = AgentAction(
            agent_id="copilot-agent-001",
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
        r2 = firewall.validate_action(valid_action)
        console.print(f"\n[bold]Corrected action (Enrolled):[/bold] [green]ALLOWED[/green]" if r2.allowed else "[red]BLOCKED[/red]")
    else:
        print("Agent's Reasoning:", agent_reasoning)
        print("\nProposed Action: ApproveBenefit with applicantStatus=Active\n")
        result = firewall.validate_action(invalid_action)
        print("Result:", "ALLOWED" if result.allowed else "BLOCKED")
        for v in result.violations:
            print(f"  - {v.message}")
        print(f"\nFirewall: {result.reasoning}")
        print("\nCorrect Action: Wait until applicantStatus = 'Enrolled' or 'Renewed'")


if __name__ == "__main__":
    main()
