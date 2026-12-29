"""
Interactive Plotly coordinate-plane visualization for geometric transformations.
Overlays original image frame, transformed polygon, corner trajectories,
and transformed standard basis vectors (e1', e2').
"""

from __future__ import annotations

import numpy as np
import plotly.graph_objects as go

from src.transform_engine import WarpOutput


PAPER_BG = "#FFFFFF"
PLOT_BG = "#F8FAFC"
GRID_COLOR = "#E2E8F0"
AXIS_COLOR = "#94A3B8"
INK_DARK = "#0F172A"

COL_ORIG = "#64748B"
COL_TRANS = "#0D9488"
COL_TRANS_FILL = "rgba(13, 148, 136, 0.14)"
COL_E1 = "#EA580C"
COL_E2 = "#2563EB"


def build_coordinate_plane_figure(
    warp: WarpOutput,
    matrix_3x3: np.ndarray,
    show_basis: bool = True,
) -> go.Figure:
    """Plot centered Cartesian original vs transformed bounding frames plus basis arrows."""
    fig = go.Figure()

    orig = warp.original_corners
    trans = warp.transformed_corners
    corner_labels = ["TL", "TR", "BR", "BL"]

    orig_loop = np.vstack([orig, orig[0:1]])
    trans_loop = np.vstack([trans, trans[0:1]])

    fig.add_trace(
        go.Scatter(
            x=orig_loop[:, 0],
            y=orig_loop[:, 1],
            mode="lines+markers",
            name="Original frame",
            line=dict(color=COL_ORIG, width=2.0, dash="dash"),
            marker=dict(size=6, color=COL_ORIG),
            hovertemplate="Original<br>x: %{x:.1f} px<br>y: %{y:.1f} px<extra></extra>",
        )
    )

    fig.add_trace(
        go.Scatter(
            x=trans_loop[:, 0],
            y=trans_loop[:, 1],
            mode="lines+markers",
            fill="toself",
            fillcolor=COL_TRANS_FILL,
            name="Transformed frame",
            line=dict(color=COL_TRANS, width=2.8),
            marker=dict(size=7, color=COL_TRANS),
            hovertemplate="Transformed<br>x': %{x:.1f} px<br>y': %{y:.1f} px<extra></extra>",
        )
    )

    disp_x, disp_y = [], []
    for i in range(4):
        if np.linalg.norm(trans[i] - orig[i]) > 1.0:
            disp_x.extend([orig[i, 0], trans[i, 0], None])
            disp_y.extend([orig[i, 1], trans[i, 1], None])
    if disp_x:
        fig.add_trace(
            go.Scatter(
                x=disp_x,
                y=disp_y,
                mode="lines",
                name="Corner trajectories",
                line=dict(color="rgba(234, 88, 12, 0.55)", width=1.4, dash="dot"),
                hoverinfo="skip",
            )
        )

    for i, lbl in enumerate(corner_labels):
        fig.add_annotation(
            x=float(trans[i, 0]),
            y=float(trans[i, 1]),
            text=f"{lbl}'",
            showarrow=False,
            yshift=12 if trans[i, 1] >= 0 else -12,
            font=dict(family="JetBrains Mono, monospace", size=10, color=COL_TRANS),
        )

    if show_basis:
        basis_len = min(
            float(np.max(np.abs(orig[:, 0]))),
            float(np.max(np.abs(orig[:, 1]))),
        ) * 0.55
        origin_t = (matrix_3x3 @ np.array([0.0, 0.0, 1.0]))[:2]
        e1_t = (matrix_3x3 @ np.array([basis_len, 0.0, 1.0]))[:2]
        e2_t = (matrix_3x3 @ np.array([0.0, basis_len, 1.0]))[:2]

        fig.add_trace(
            go.Scatter(
                x=[origin_t[0], e1_t[0]],
                y=[origin_t[1], e1_t[1]],
                mode="lines+markers",
                name="Transformed basis e1'",
                line=dict(color=COL_E1, width=3.0),
                marker=dict(size=[4, 7], color=COL_E1),
            )
        )
        fig.add_annotation(
            x=float(e1_t[0]),
            y=float(e1_t[1]),
            ax=float(origin_t[0]),
            ay=float(origin_t[1]),
            xref="x",
            yref="y",
            axref="x",
            ayref="y",
            showarrow=True,
            arrowhead=3,
            arrowsize=1.1,
            arrowwidth=2.2,
            arrowcolor=COL_E1,
        )

        fig.add_trace(
            go.Scatter(
                x=[origin_t[0], e2_t[0]],
                y=[origin_t[1], e2_t[1]],
                mode="lines+markers",
                name="Transformed basis e2'",
                line=dict(color=COL_E2, width=3.0),
                marker=dict(size=[4, 7], color=COL_E2),
            )
        )
        fig.add_annotation(
            x=float(e2_t[0]),
            y=float(e2_t[1]),
            ax=float(origin_t[0]),
            ay=float(origin_t[1]),
            xref="x",
            yref="y",
            axref="x",
            ayref="y",
            showarrow=True,
            arrowhead=3,
            arrowsize=1.1,
            arrowwidth=2.2,
            arrowcolor=COL_E2,
        )

    all_pts = np.vstack([orig, trans, np.zeros((1, 2))])
    lim = max(120.0, float(np.max(np.abs(all_pts))) * 1.24)

    fig.update_layout(
        paper_bgcolor=PAPER_BG,
        plot_bgcolor=PLOT_BG,
        height=450,
        margin=dict(l=52, r=24, t=42, b=72),
        font=dict(family="Plus Jakarta Sans, sans-serif", color=INK_DARK, size=12),
        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.18,
            xanchor="center",
            x=0.5,
            bgcolor="rgba(255,255,255,0.85)",
            font=dict(size=11),
        ),
        xaxis=dict(
            title="x (px, origin at image center)",
            range=[-lim, lim],
            gridcolor=GRID_COLOR,
            zeroline=True,
            zerolinecolor=AXIS_COLOR,
            zerolinewidth=1.6,
        ),
        yaxis=dict(
            title="y (px, positive up)",
            range=[-lim, lim],
            scaleanchor="x",
            scaleratio=1,
            gridcolor=GRID_COLOR,
            zeroline=True,
            zerolinecolor=AXIS_COLOR,
            zerolinewidth=1.6,
        ),
    )
    return fig
