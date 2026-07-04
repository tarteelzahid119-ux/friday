"""Main CLI for F.R.I.D.A.Y.

This is where the user interacts with the assistant.
It handles both:
- Interactive mode: `friday` (drops into a chat loop)
- One-shot mode: `friday "do something"` (runs one command and exits)
"""

import sys
from typing import Optional
import typer
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from rich.text import Text
from openai import OpenAI

from config import Config
from database import db
from brain import Brain


# Create Rich console for fancy output
console = Console()
app = typer.Typer(help="F.R.I.D.A.Y - Your personal AI assistant")


def show_due_reminders() -> None:
    """Check and display any reminders that are due."""
    reminders = db.get_due_reminders()
    if reminders:
        reminder_text = "\n".join([f"• {r['text']}" for r in reminders])
        console.print(
            Panel(reminder_text, title="[yellow]Reminders[/yellow]", border_style="yellow")
        )
        # Mark them as seen (in a real app, you might ask before dismissing)
        for reminder in reminders:
            db.mark_reminder_done(reminder['id'])


def interactive_chat() -> None:
    """Drop into interactive chat mode."""
    console.print(
        Panel(
            "[bold cyan]F.R.I.D.A.Y[/bold cyan] - Personal AI Assistant\n"
            "[dim]Type 'quit' to exit[/dim]",
            border_style="cyan"
        )
    )
    
    # Show any due reminders
    show_due_reminders()
    
    # Create brain (LLM connector)
    brain = Brain()
    
    # Chat loop
    while True:
        try:
            user_input = Prompt.ask("[cyan]You[/cyan]")
            
            if user_input.lower() in ("quit", "exit", "q"):
                console.print("[yellow]Goodbye![/yellow]")
                break
            
            if not user_input.strip():
                continue
            
            # Send to brain and get response
            with console.status("[bold green]Thinking...[/bold green]"):
                response = brain.chat(user_input)
            
            console.print(f"[bold magenta]F.R.I.D.A.Y[/bold magenta]: {response}")
            
        except KeyboardInterrupt:
            console.print("\n[yellow]Interrupted. Type 'quit' to exit.[/yellow]")
        except Exception as e:
            console.print(f"[red]Error: {e}[/red]")


def one_shot(command: str) -> None:
    """Run a single command and exit."""
    show_due_reminders()
    brain = Brain()
    
    with console.status("[bold green]Processing...[/bold green]"):
        response = brain.chat(command)
    
    console.print(response)


@app.command()
def main(
    command: Optional[str] = typer.Argument(None, help="Command to run (optional)")
) -> None:
    """F.R.I.D.A.Y - Your personal AI assistant."""
    try:
        if command:
            # One-shot mode
            one_shot(command)
        else:
            # Interactive mode
            interactive_chat()
    except Exception as e:
        console.print(f"[red]Fatal error: {e}[/red]")
        sys.exit(1)


if __name__ == "__main__":
    app()
