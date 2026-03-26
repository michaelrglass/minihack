#!/usr/bin/env python3
"""
MiniHack CLI - Command-line interface for AI agents

This CLI provides a simple interface for agents to interact with the MiniHack service.
Uses Typer for argument parsing and Rich for beautiful terminal output.
"""

import typer
import requests
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from typing import Optional

app = typer.Typer(
    help="MiniHack CLI for AI agents",
    add_completion=False,
)
console = Console()

BASE_URL = "http://127.0.0.1:8000"


@app.command()
def start():
    """
    Start a new MiniHack game session.

    This command can only be called once per session.
    Returns the initial game state and available actions.
    
    The environment and settings are configured in config.json.

    Example:
        minihack start
    """
    try:
        response = requests.post(f"{BASE_URL}/start")
        response.raise_for_status()
        data = response.json()

        console.print(
            Panel(
                f"[bold green]✓ Game Started![/bold green]\n\n{data['message']}",
                title="MiniHack",
                border_style="green",
            )
        )

        if data.get("game_message"):
            console.print(f"\n[italic cyan]Game: {data['game_message']}[/italic cyan]")

        if data.get("render"):
            console.print("\n[bold]Current State:[/bold]")
            console.print(data["render"])

        if data.get("available_actions"):
            console.print("\n[bold]Available Actions:[/bold]")
            table = Table(show_header=False, box=None)
            table.add_column("ID", style="cyan", width=6)
            table.add_column("Action", style="white")

            # Show first actions
            for i, action in enumerate(data["available_actions"]):
                table.add_row(f"{i}", action)

            console.print(table)

    except requests.exceptions.HTTPError as e:
        try:
            error_detail = e.response.json()["detail"]
        except:
            error_detail = str(e)
        console.print(f"[bold red]Error:[/bold red] {error_detail}", style="red")
        raise typer.Exit(1)
    except requests.exceptions.ConnectionError:
        console.print(
            "[bold red]Error:[/bold red] Cannot connect to MiniHack service. Is it running?",
            style="red",
        )
        raise typer.Exit(1)
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {str(e)}", style="red")
        raise typer.Exit(1)


@app.command()
def action(action_id: int = typer.Argument(..., help="Action ID to execute")):
    """
    Execute an action in the current game.

    Takes an integer action ID and returns the resulting game state.
    If the game is finished, returns a completion message.

    Example:
        minihack action 0
        minihack action 15
    """
    try:
        response = requests.post(f"{BASE_URL}/action", json={"action": action_id})
        response.raise_for_status()
        data = response.json()

        if data["done"]:
            console.print(
                Panel(
                    f"[bold yellow]🏁 {data['message']}[/bold yellow]",
                    title="Task Complete",
                    border_style="yellow",
                )
            )
            return
        """
        console.print(
            Panel(
                f"[bold blue]→ Action {action_id} executed[/bold blue]\n\n{data['message']}",
                title="MiniHack",
                border_style="blue",
            )
        )
        """

        if data.get("game_message"):
            console.print(f"\n[italic cyan]Game: {data['game_message']}[/italic cyan]")

        if data.get("render"):
            console.print("\n[bold]Current State:[/bold]")
            console.print(data["render"])

    except requests.exceptions.HTTPError as e:
        try:
            error_detail = e.response.json()["detail"]
        except:
            error_detail = str(e)
        console.print(f"[bold red]Error:[/bold red] {error_detail}", style="red")
        raise typer.Exit(1)
    except requests.exceptions.ConnectionError:
        console.print(
            "[bold red]Error:[/bold red] Cannot connect to MiniHack service. Is it running?",
            style="red",
        )
        raise typer.Exit(1)
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {str(e)}", style="red")
        raise typer.Exit(1)


@app.command()
def status():
    """
    Check the current game status.

    Shows whether the service is running, if a game has been started,
    and if the game has finished.

    Example:
        minihack status
    """
    try:
        response = requests.get(f"{BASE_URL}/health")
        response.raise_for_status()
        data = response.json()

        table = Table(title="Game Status", show_header=False)
        table.add_column("Property", style="cyan", width=20)
        table.add_column("Value", style="green")

        table.add_row("Service", data["status"].upper())
        table.add_row("Game Started", "✓ Yes" if data["started"] else "✗ No")
        table.add_row("Game Finished", "✓ Yes" if data["done"] else "✗ No")
        table.add_row("Total Steps", str(data.get("total_steps", 0)))

        console.print(table)

        if data.get("available_actions"):
            console.print("\n[bold]Available Actions:[/bold]")
            table = Table(show_header=False, box=None)
            table.add_column("ID", style="cyan", width=6)
            table.add_column("Action", style="white")

            # Show first actions
            for i, action in enumerate(data["available_actions"]):
                table.add_row(f"{i}", action)

            console.print(table)
    except requests.exceptions.ConnectionError:
        console.print(
            "[bold red]Error:[/bold red] Cannot connect to MiniHack service. Is it running?",
            style="red",
        )
        raise typer.Exit(1)
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {str(e)}", style="red")
        raise typer.Exit(1)


if __name__ == "__main__":
    app()

# Made with Bob
