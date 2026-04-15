"""
CATERYA CLI v2.0

Usage:
  caterya evaluate --predictions 0,1,1,0 --ground-truth 0,1,0,0
  caterya serve --port 8000
  caterya report --input results.json --format html
  caterya compliance --input results.json --regulations EU_AI_ACT,NIST_AI_RMF

Author: Ary HH (Caterya Technology)
"""

from __future__ import annotations

import asyncio
import json
from typing import Optional

import typer
from rich import print as rprint
from rich.panel import Panel
from rich.table import Table

from caterya import CATERYAEvaluator, __version__

app = typer.Typer(
    name="caterya",
    help="CATERYA Framework v2.0 — Physics-Inspired Ethical AI Evaluation",
    rich_markup_mode="rich",
)


@app.command()
def version() -> None:
    """Show CATERYA version."""
    rprint(f"[bold blue]CATERYA Framework[/] v{__version__}")
    rprint("[dim]Author: Ary HH (Caterya Technology) | cateryatechnology@proton.me[/]")


@app.command()
def evaluate(
    predictions: str = typer.Option(..., help="Comma-separated predictions (e.g. 0,1,1,0)"),
    ground_truth: Optional[str] = typer.Option(None, help="Comma-separated ground truth labels"),
    probabilities: Optional[str] = typer.Option(None, help="Comma-separated probabilities"),
    sensitive: Optional[str] = typer.Option(None, help="JSON sensitive attributes"),
    context: str = typer.Option("general", help="Deployment context"),
    model_id: Optional[str] = typer.Option(None, help="Model identifier"),
    output_json: bool = typer.Option(False, "--json", help="Output as JSON"),
    quantum: bool = typer.Option(False, "--quantum", help="Enable quantum evaluation"),
) -> None:
    """Evaluate an AI model using CATERYA Framework."""

    preds = [int(x.strip()) for x in predictions.split(",")]
    gt = [int(x.strip()) for x in ground_truth.split(",")] if ground_truth else None
    probs = [float(x.strip()) for x in probabilities.split(",")] if probabilities else None
    sens = json.loads(sensitive) if sensitive else None

    model_output: dict = {"predictions": preds}
    if probs:
        model_output["probabilities"] = probs

    evaluator = CATERYAEvaluator(enable_quantum=quantum)

    async def _run():
        result = await evaluator.evaluate(
            model_output=model_output,
            ground_truth=gt,
            sensitive_attributes=sens,
            context=context,
            model_id=model_id,
        )
        return result

    result = asyncio.run(_run())

    if output_json:
        rprint(json.dumps(result.to_dict(), indent=2))
        return

    # Rich formatted output
    rprint(Panel.fit(
        f"[bold green]CATERYA Open Score: {result.open_score:.3f}[/]  "
        f"[yellow]Grade: {result.open_score_breakdown.grade}[/]  "
        f"[blue]Phase: {result.golden_triangle.phase}[/]",
        title="[bold]CATERYA Framework v2.0 Evaluation[/]",
        border_style="blue",
    ))

    table = Table(title="Pillar Breakdown", show_header=True, header_style="bold magenta")
    table.add_column("Pillar", style="cyan")
    table.add_column("Score", justify="right")
    table.add_column("Status")

    def _status(score: float) -> str:
        if score >= 0.80:
            return "[green]●[/]"
        if score >= 0.60:
            return "[yellow]●[/]"
        return "[red]●[/]"

    table.add_row(
        "Bias & Fairness",
        f"{result.pillars.bias_fairness.ethical_energy_score:.3f}",
        _status(result.pillars.bias_fairness.ethical_energy_score),
    )
    table.add_row(
        "Interpretability",
        f"{result.pillars.interpretability.coherence_score:.3f}",
        _status(result.pillars.interpretability.coherence_score),
    )
    table.add_row(
        "Robustness",
        f"{result.pillars.robustness.stability_index:.3f}",
        _status(result.pillars.robustness.stability_index),
    )
    table.add_row(
        "Transparency",
        f"{result.pillars.transparency.provenance_score:.3f}",
        _status(result.pillars.transparency.provenance_score),
    )

    rprint(table)

    gt_table = Table(title="Golden Triangle", show_header=True, header_style="bold cyan")
    gt_table.add_column("Component")
    gt_table.add_column("Value", justify="right")
    gt_table.add_row("Entropy (Diversity)", f"{result.golden_triangle.entropy:.3f}")
    gt_table.add_row("Symmetry (Fairness)", f"{result.golden_triangle.symmetry:.3f}")
    gt_table.add_row("Information (Clarity)", f"{result.golden_triangle.information:.3f}")
    gt_table.add_row("[bold]Triangle Score[/]", f"[bold]{result.golden_triangle.score:.3f}[/]")

    rprint(gt_table)

    if result.warnings:
        for w in result.warnings:
            rprint(f"[yellow]⚠ {w}[/]")

    if result.pillars.bias_fairness.bias_traps:
        rprint(f"\n[red]🚨 Bias Traps Detected: {', '.join(result.pillars.bias_fairness.bias_traps)}[/]")


@app.command()
def serve(
    host: str = typer.Option("0.0.0.0", help="Host to bind"),
    port: int = typer.Option(8000, help="Port to bind"),
    workers: int = typer.Option(1, help="Number of worker processes"),
) -> None:
    """Start the CATERYA REST API server."""
    rprint(f"[bold blue]Starting CATERYA API v{__version__}[/] on {host}:{port}")

    import uvicorn
    from caterya.api import app as api_app

    uvicorn.run(api_app, host=host, port=port, workers=workers, log_level="info")


@app.command()
def compliance(
    input_json: str = typer.Option(..., "--input", help="Path to CATERYA result JSON"),
    regulations: str = typer.Option(
        "EU_AI_ACT,NIST_AI_RMF,ISO_42001,ID_AI_ETHICS_2026",
        help="Comma-separated regulation codes",
    ),
) -> None:
    """Run regulatory compliance check on a CATERYA result."""
    with open(input_json) as f:
        data = json.load(f)

    rprint(f"[dim]Loaded result for model: {data.get('model_id', 'unknown')}[/]")
    rprint("[yellow]Note: Full compliance check requires a CATERYAResult object.[/]")
    rprint("[yellow]Pass the result object programmatically for complete analysis.[/]")


if __name__ == "__main__":
    app()
