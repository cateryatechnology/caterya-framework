"""
Fairness Energy Map — 3D Plotly Visualization

Physics metaphor: The fairness landscape is a multidimensional energy surface.
Bias corresponds to valleys (local minima) in this surface.
The evaluator's job is to identify these valleys and compute the energy
gradient needed to escape them.

Author: Ary HH (Caterya Technology)
"""

from __future__ import annotations

from typing import Any

import numpy as np


def plot_fairness_energy_map(
    symmetry_index: float,
    ethical_energy_score: float,
    group_metrics: dict[str, dict[str, float]] | None = None,
    title: str = "CATERYA Fairness Energy Landscape",
) -> Any:
    """
    Generate a 3D Plotly visualization of the fairness energy landscape.

    Returns a plotly Figure object.
    """
    try:
        import plotly.graph_objects as go
    except ImportError as e:
        raise ImportError("Install plotly: pip install plotly") from e

    # Generate energy surface
    x = np.linspace(0, 1, 50)
    y = np.linspace(0, 1, 50)
    X, Y = np.meshgrid(x, y)

    # Energy landscape: valleys = bias traps, peak = fairness optimum
    Z = (
        np.sin(X * np.pi) * np.cos(Y * np.pi)
        + 0.3 * np.sin(2 * X * np.pi) * np.sin(2 * Y * np.pi)
        - 0.5 * ((X - 0.5) ** 2 + (Y - 0.5) ** 2)
        + ethical_energy_score * 0.5
    )

    fig = go.Figure()

    # Surface plot
    fig.add_trace(
        go.Surface(
            x=X,
            y=Y,
            z=Z,
            colorscale="RdYlGn",
            showscale=True,
            colorbar=dict(title="Ethical Energy", x=1.0),
            opacity=0.85,
        )
    )

    # Current position marker
    si_x = symmetry_index
    si_y = ethical_energy_score
    si_z = float(
        np.sin(si_x * np.pi) * np.cos(si_y * np.pi)
        + 0.3 * np.sin(2 * si_x * np.pi) * np.sin(2 * si_y * np.pi)
        - 0.5 * ((si_x - 0.5) ** 2 + (si_y - 0.5) ** 2)
        + ethical_energy_score * 0.5
    )

    fig.add_trace(
        go.Scatter3d(
            x=[si_x],
            y=[si_y],
            z=[si_z + 0.1],
            mode="markers+text",
            marker=dict(size=12, color="blue", symbol="diamond"),
            text=["Current Position"],
            textposition="top center",
            name="Model Position",
        )
    )

    # Add group positions if available
    if group_metrics:
        for group_name, metrics in list(group_metrics.items())[:5]:
            gx = metrics.get("prediction_rate", 0.5)
            gy = metrics.get("accuracy", 0.5)
            gz = float(
                np.sin(gx * np.pi) * np.cos(gy * np.pi) + ethical_energy_score * 0.3
            )
            fig.add_trace(
                go.Scatter3d(
                    x=[gx], y=[gy], z=[gz + 0.05],
                    mode="markers+text",
                    marker=dict(size=8, symbol="circle"),
                    text=[group_name],
                    textposition="top center",
                    name=group_name,
                )
            )

    fig.update_layout(
        title=dict(text=title, x=0.5),
        scene=dict(
            xaxis_title="Symmetry Index",
            yaxis_title="Ethical Energy",
            zaxis_title="Fairness Landscape Height",
            bgcolor="rgba(240,240,250,1)",
        ),
        margin=dict(l=0, r=0, t=50, b=0),
        paper_bgcolor="white",
    )

    return fig
