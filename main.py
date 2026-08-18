import asyncio
import argparse
import sys
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.markdown import Markdown
from rich.prompt import Prompt, FloatPrompt
from rich.table import Table

from gift_advisor.runner import GiftAdvisorPipelineRunner
from gift_advisor.config import DEFAULT_MODEL

console = Console()

def print_banner():
    banner_text = """
    ╔═══════════════════════════════════════════════════════════════════════╗
    ║               🎁  MULTI-AGENT GIFT IDEA GENERATOR  🎁                ║
    ║                     Powered by Google ADK & Gemini                    ║
    ╚═══════════════════════════════════════════════════════════════════════╝
    Pipeline:
      1. Profile Analyzer ➔ 2. Idea Finder ➔ 3. Budget Filter
    """
    console.print(f"[bold cyan]{banner_text}[/bold cyan]")


async def run_cli(
    recipient: str,
    occasion: str,
    relationship: str,
    budget: float,
    currency: str,
    model: str,
    export_path: str = None,
):
    print_banner()

    table = Table(title="Input Specifications", show_header=True, header_style="bold magenta")
    table.add_column("Parameter", style="cyan")
    table.add_column("Value", style="green")
    table.add_row("Recipient Notes", recipient)
    table.add_row("Relationship", relationship)
    table.add_row("Occasion", occasion)
    table.add_row("Maximum Budget", f"{budget:.2f} {currency}")
    table.add_row("Gemini Model", model)
    console.print(table)
    console.print()

    runner = GiftAdvisorPipelineRunner(model_name=model)

    with Progress(
        SpinnerColumn(spinner_name="dots"),
        TextColumn("[bold yellow]{task.description}"),
        console=console,
        transient=False,
    ) as progress:
        task = progress.add_task("[1/3] Profile Analyzer Agent is decoding recipient persona...", total=None)

        def on_step(agent_name: str, content: str):
            if agent_name == "profile_analyzer":
                progress.update(task, description="[2/3] Idea Finder Agent is brainstorming candidate gift ideas...")
            elif agent_name == "idea_finder":
                progress.update(task, description=f"[3/3] Budget Filter Agent is auditing candidates against {budget} {currency} limit...")
            elif agent_name == "budget_filter":
                progress.update(task, description="[✓] All agents have completed their recommendations!")

        result = await runner.run(
            recipient_input=recipient,
            occasion=occasion,
            relationship=relationship,
            budget_limit=budget,
            currency=currency,
            on_step_callback=on_step,
        )

        progress.update(task, description="[bold green]✓ Multi-Agent Pipeline Completed Successfully![/bold green]")

    # Display Agent 1 Output
    if result.recipient_profile:
        console.print()
        console.print(Panel(
            Markdown(result.recipient_profile),
            title="[bold magenta]👤 Step 1: Recipient Profile Analysis[/bold magenta]",
            border_style="magenta",
            expand=False,
        ))

    # Display Agent 2 Output
    if result.candidate_gift_ideas:
        console.print()
        console.print(Panel(
            Markdown(result.candidate_gift_ideas),
            title="[bold yellow]💡 Step 2: Brainstormed Candidate Ideas[/bold yellow]",
            border_style="yellow",
            expand=False,
        ))

    # Display Agent 3 Output
    if result.final_gift_recommendations:
        console.print()
        console.print(Panel(
            Markdown(result.final_gift_recommendations),
            title="[bold green]🏆 Step 3: Final Budget-Filtered Gift Curation Report[/bold green]",
            border_style="green",
            expand=False,
        ))
    else:
        console.print("[yellow]No final report captured in state. Check events log.[/yellow]")

    # Export output if requested
    if export_path and result.final_gift_recommendations:
        full_content = f"# Gift Recommendations Report\n\n**Recipient:** {recipient}\n**Relationship:** {relationship}\n**Occasion:** {occasion}\n**Budget Limit:** {budget:.2f} {currency}\n\n---\n\n{result.final_gift_recommendations}\n\n---\n\n## 💡 Brainstormed Candidates\n{result.candidate_gift_ideas}\n\n---\n\n## 👤 Recipient Persona Profile\n{result.recipient_profile}\n"
        with open(export_path, "w", encoding="utf-8") as f:
            f.write(full_content)
        console.print(f"\n[bold green]✓ Successfully exported report to: {export_path}[/bold green]")


def parse_args():
    parser = argparse.ArgumentParser(description="Multi-Agent Gift Idea Generator with Google ADK")
    parser.add_argument("--recipient", type=str, help="Description of the recipient")
    parser.add_argument("--occasion", type=str, default="Birthday", help="Occasion for the gift")
    parser.add_argument("--relationship", type=str, default="Friend", help="Relationship to recipient")
    parser.add_argument("--budget", type=float, default=50.0, help="Maximum budget limit")
    parser.add_argument("--currency", type=str, default="USD", help="Currency symbol or code (e.g. USD, EUR, GBP)")
    parser.add_argument("--model", type=str, default=DEFAULT_MODEL, help="Gemini model name")
    parser.add_argument("--export", type=str, default=None, help="Filepath to export results (e.g. report.md)")
    parser.add_argument("--interactive", action="store_true", help="Launch interactive prompt mode")
    return parser.parse_args()


def main():
    args = parse_args()

    if args.interactive or not args.recipient:
        print_banner()
        console.print("[bold cyan]Enter recipient details to begin:[/bold cyan]\n")
        recipient = Prompt.ask("[bold white]Describe the recipient (hobbies, age, likes, dislikes, habits)[/bold white]", default="29-year-old sister who loves specialty pour-over coffee, indoor plants, and cozy novels, but hates clutter and cheap plastic knick-knacks")
        relationship = Prompt.ask("[bold white]Relationship[/bold white]", default="Sister")
        occasion = Prompt.ask("[bold white]Occasion[/bold white]", default="Birthday")
        budget = FloatPrompt.ask("[bold white]Maximum Budget Limit[/bold white]", default=50.0)
        currency = Prompt.ask("[bold white]Currency[/bold white]", default="USD")
        model = Prompt.ask("[bold white]Model Name[/bold white]", default=DEFAULT_MODEL)
        export_path = Prompt.ask("[bold white]Export Filepath (optional, e.g. report.md)[/bold white]", default="")
        export_path = export_path.strip() or None
    else:
        recipient = args.recipient
        relationship = args.relationship
        occasion = args.occasion
        budget = args.budget
        currency = args.currency
        model = args.model
        export_path = args.export

    asyncio.run(
        run_cli(
            recipient=recipient,
            occasion=occasion,
            relationship=relationship,
            budget=budget,
            currency=currency,
            model=model,
            export_path=export_path,
        )
    )


if __name__ == "__main__":
    main()
