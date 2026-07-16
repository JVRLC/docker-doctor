"""Docker Doctor command line interface."""

from __future__ import annotations

import sys
from pathlib import Path

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from doctor import __version__
from doctor.analyzer import analyze
from doctor.database import get_database
from doctor.docker import DockerUnavailable
from doctor.inspector import inspect_container
from doctor.report import build_report, run_doctor
from doctor.search import search
from doctor.utils import Entry, Finding

app = typer.Typer(help="Diagnose Docker like a pro.", add_completion=False)
console = Console()

STATUS_STYLE = {"ok": "green", "warn": "yellow", "error": "red", "skip": "dim"}


def _render_entry(entry: Entry) -> None:
    body = [
        f"[bold]{entry.title}[/bold]",
        f"[dim]{entry.category}[/dim]  code=[cyan]{entry.code}[/cyan]"
        + (f"  signal=[magenta]{entry.signal}[/magenta]" if entry.signal else ""),
        "",
        entry.description,
    ]
    if entry.cause:
        body += ["", f"[bold]Cause[/bold]: {entry.cause}"]
    if entry.diagnosis:
        body += [f"[bold]Diagnosis[/bold]: {entry.diagnosis}"]
    if entry.commands:
        body += ["", "[bold]Commands[/bold]:"] + [f"  $ {c}" for c in entry.commands]
    if entry.solutions:
        body += ["", "[bold]Solutions[/bold]:"] + [f"  - {s}" for s in entry.solutions]
    if entry.prevention:
        body += ["", "[bold]Prevention[/bold]:"] + [f"  - {s}" for s in entry.prevention]
    if entry.documentation:
        body += ["", "[bold]Docs[/bold]:"] + [f"  {d}" for d in entry.documentation]
    console.print(Panel("\n".join(body), border_style="cyan", expand=False))


def _render_findings(findings: list[Finding], title: str) -> None:
    table = Table(title=title, show_lines=False)
    table.add_column("Check", style="bold")
    table.add_column("Status")
    table.add_column("Detail")
    for f in findings:
        style = STATUS_STYLE.get(f.status, "white")
        table.add_row(f.name, f"[{style}]{f.status}[/{style}]", f.detail)
    console.print(table)


@app.command()
def explain(code: str = typer.Argument(..., help="Exit code or signal, e.g. 137 or SIGKILL")):
    """Explain an exit code or signal."""
    entry = get_database().get(code)
    if not entry:
        console.print(f"[red]No entry for '{code}'.[/red] Try 'docker-doctor search {code}'.")
        raise typer.Exit(1)
    _render_entry(entry)


@app.command()
def search_cmd(query: str = typer.Argument(..., metavar="QUERY", help="Term to search for")):
    """Search the knowledge base."""
    results = search(query)
    if not results:
        console.print(f"[yellow]No match for '{query}'.[/yellow]")
        raise typer.Exit(1)
    table = Table(title=f"Results for '{query}'")
    table.add_column("Code", style="cyan")
    table.add_column("Category", style="dim")
    table.add_column("Title")
    table.add_column("Score", justify="right")
    for entry, score in results:
        table.add_row(entry.code, entry.category, entry.title, f"{score:.0f}")
    console.print(table)


@app.command()
def analyze_cmd(
    file: Path = typer.Argument(None, help="Log file to analyze. Omit to read from stdin."),
):
    """Analyze a Docker log from a file or stdin."""
    if file:
        text = file.read_text(encoding="utf-8", errors="replace")
    else:
        console.print("[dim]Paste the log, then press Ctrl-D:[/dim]")
        text = sys.stdin.read()

    diagnoses = analyze(text)
    if not diagnoses:
        console.print("[yellow]No known pattern detected.[/yellow]")
        raise typer.Exit(1)

    for d in diagnoses:
        pct = int(d.confidence * 100)
        console.print(
            f"[bold]{d.entry.title}[/bold] "
            f"([cyan]{d.entry.code}[/cyan], {d.entry.category}) "
            f"— confidence [green]{pct}%[/green]  [dim]{d.matched_on}[/dim]"
        )
    console.print()
    _render_entry(diagnoses[0].entry)


@app.command()
def doctor():
    """Check the local Docker environment."""
    _render_findings(run_doctor(), "Docker environment")


@app.command()
def inspect(container: str = typer.Argument(..., help="Container name or ID")):
    """Inspect a container and diagnose its state."""
    try:
        findings = inspect_container(container)
    except DockerUnavailable as exc:
        console.print(f"[red]Docker unavailable:[/red] {exc}")
        raise typer.Exit(2)
    _render_findings(findings, f"Container '{container}'")


@app.command()
def report():
    """Full environment report with recommendations."""
    data = build_report()
    _render_findings([Finding(**f) for f in data["findings"]], "Report")
    if data["recommendations"]:
        console.print("\n[bold]Recommendations[/bold]:")
        for tip in data["recommendations"]:
            console.print(f"  - {tip}")
    else:
        console.print("\n[green]No problems detected.[/green]")


@app.command()
def version():
    """Show the Docker Doctor version."""
    console.print(f"docker-doctor {__version__}")


# Typer uses the function name as the command; expose the intended names.
app.registered_commands[1].name = "search"
app.registered_commands[2].name = "analyze"


if __name__ == "__main__":
    app()