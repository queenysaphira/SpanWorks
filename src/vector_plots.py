"""
Interactive Plotly 2D/3D vector visualizations, live Home Hero 3D showcase,
and Matplotlib static plots for PDF export.
Styled for the BASIS Precision Engineering Studio palette.
"""

from __future__ import annotations

from io import BytesIO
from typing import List, Optional, Tuple
import math
import numpy as np
import plotly.graph_objects as go
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

from src.vector_math import VectorOperationResult, fmt


# Precision Engineering Studio Palette
PAPER_BG = "#FFFFFF"
PLOT_BG = "#F8FAFC"
GRID_COLOR = "#E2E8F0"
AXIS_COLOR = "#94A3B8"
INK_DARK = "#0F172A"
INK_MUTED = "#64748B"

COL_A = "#0D9488"       # Precision Teal — Vector A
COL_B = "#2563EB"       # Royal Cobalt — Vector B
COL_RES = "#EA580C"     # Signal Coral — Resultant / Primary output
COL_AUX = "#D97706"     # Amber — Auxiliary (unit vector, perpendicular, -B, angle arc)
COL_FILL = "rgba(13, 148, 136, 0.12)"


def build_hero_3d_showcase() -> go.Figure:
    """
    Build a sleek interactive 3D cross-product & spanned-plane visual
    mounted directly inside the dark Obsidian Hero on the Overview page.
    """
    a = np.array([2.4, 0.6, 0.5])
    b = np.array([0.4, 2.3, 0.8])
    c = np.cross(a, b)
    c_scaled = c / np.linalg.norm(c) * 2.55
    ab = a + b

    fig = go.Figure()

    # Translucent spanned parallelogram
    fig.add_trace(
        go.Mesh3d(
            x=[0, a[0], ab[0], b[0]],
            y=[0, a[1], ab[1], b[1]],
            z=[0, a[2], ab[2], b[2]],
            i=[0, 0],
            j=[1, 2],
            k=[2, 3],
            color="#2DD4BF",
            opacity=0.22,
            name="Span(A, B)",
            hoverinfo="skip",
        )
    )
    fig.add_trace(
        go.Scatter3d(
            x=[0, a[0], ab[0], b[0], 0],
            y=[0, a[1], ab[1], b[1], 0],
            z=[0, a[2], ab[2], b[2], 0],
            mode="lines",
            showlegend=False,
            line=dict(color="rgba(94, 234, 212, 0.55)", width=2, dash="dot"),
            hoverinfo="skip",
        )
    )

    def dark_vec(end: np.ndarray, col: str, label: str, width: float = 6.0) -> None:
        length = float(np.linalg.norm(end))
        u = end / length
        cone = 0.42
        fig.add_trace(
            go.Scatter3d(
                x=[0, end[0]],
                y=[0, end[1]],
                z=[0, end[2]],
                mode="lines+markers",
                name=label,
                line=dict(color=col, width=width),
                marker=dict(size=[3, 4], color=col),
                hovertemplate=f"<b>{label}</b><br>({end[0]:.2f}, {end[1]:.2f}, {end[2]:.2f})<extra></extra>",
            )
        )
        fig.add_trace(
            go.Cone(
                x=[end[0]],
                y=[end[1]],
                z=[end[2]],
                u=[u[0] * cone],
                v=[u[1] * cone],
                w=[u[2] * cone],
                anchor="tip",
                sizemode="absolute",
                sizeref=cone,
                colorscale=[[0, col], [1, col]],
                showscale=False,
                showlegend=False,
                hoverinfo="skip",
            )
        )

    dark_vec(a, "#2DD4BF", "Vector A")
    dark_vec(b, "#60A5FA", "Vector B")
    dark_vec(c_scaled, "#FB923C", "Normal A x B", width=7.0)

    fig.update_layout(
        paper_bgcolor="#0F172A",
        plot_bgcolor="#0F172A",
        margin=dict(l=0, r=0, t=0, b=0),
        height=315,
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=0.02,
            xanchor="center",
            x=0.5,
            bgcolor="rgba(15, 23, 42, 0.85)",
            bordercolor="rgba(148, 163, 184, 0.2)",
            borderwidth=1,
            font=dict(family="JetBrains Mono, monospace", size=10, color="#E2E8F0"),
        ),
        scene=dict(
            aspectmode="data",
            bgcolor="#0F172A",
            xaxis=dict(
                title="",
                showticklabels=False,
                showbackground=True,
                backgroundcolor="#0F172A",
                gridcolor="rgba(148, 163, 184, 0.16)",
                zerolinecolor="rgba(148, 163, 184, 0.38)",
            ),
            yaxis=dict(
                title="",
                showticklabels=False,
                showbackground=True,
                backgroundcolor="#0F172A",
                gridcolor="rgba(148, 163, 184, 0.16)",
                zerolinecolor="rgba(148, 163, 184, 0.38)",
            ),
            zaxis=dict(
                title="",
                showticklabels=False,
                showbackground=True,
                backgroundcolor="#0F172A",
                gridcolor="rgba(148, 163, 184, 0.16)",
                zerolinecolor="rgba(148, 163, 184, 0.38)",
            ),
            camera=dict(eye=dict(x=1.55, y=1.35, z=1.08)),
        ),
    )
    return fig


def _compute_2d_bounds(points: List[np.ndarray]) -> Tuple[float, float, float, float]:
    pts = np.vstack([np.zeros((1, 2))] + [np.atleast_2d(p[:2]) for p in points if p is not None])
    max_abs = float(np.max(np.abs(pts)))
    span = max(2.5, max_abs * 1.28)
    xmin = min(-1.0, float(np.min(pts[:, 0])) - span * 0.22)
    xmax = max(1.0, float(np.max(pts[:, 0])) + span * 0.22)
    ymin = min(-1.0, float(np.min(pts[:, 1])) - span * 0.22)
    ymax = max(1.0, float(np.max(pts[:, 1])) + span * 0.22)
    half_x = max(abs(xmin), abs(xmax))
    half_y = max(abs(ymin), abs(ymax))
    limit = max(2.5, max(half_x, half_y))
    return (-limit, limit, -limit, limit)


def _add_2d_vector(
    fig: go.Figure,
    start: np.ndarray,
    end: np.ndarray,
    color: str,
    name: str,
    width: float = 3.2,
    dash: str = "solid",
    label_text: Optional[str] = None,
    show_arrow: bool = True,
) -> None:
    vec = end - start
    length = float(np.linalg.norm(vec))
    fig.add_trace(
        go.Scatter(
            x=[start[0], end[0]],
            y=[start[1], end[1]],
            mode="lines+markers",
            name=name,
            line=dict(color=color, width=width, dash=dash),
            marker=dict(size=[4, 7], color=color, symbol=["circle", "circle"]),
            hovertemplate=f"<b>{name}</b><br>x: %{{x:.3f}}<br>y: %{{y:.3f}}<extra></extra>",
        )
    )
    if show_arrow and length > 1e-6:
        fig.add_annotation(
            x=float(end[0]),
            y=float(end[1]),
            ax=float(start[0]),
            ay=float(start[1]),
            xref="x",
            yref="y",
            axref="x",
            ayref="y",
            showarrow=True,
            arrowhead=3,
            arrowsize=1.15,
            arrowwidth=max(1.8, width * 0.65),
            arrowcolor=color,
            text="",
        )
    if label_text and length > 1e-6:
        ux, uy = vec[0] / length, vec[1] / length
        fig.add_annotation(
            x=float(end[0] + ux * 0.22),
            y=float(end[1] + uy * 0.22),
            text=f"<b>{label_text}</b>",
            showarrow=False,
            font=dict(family="JetBrains Mono, monospace", size=12, color=color),
            bgcolor="rgba(255,255,255,0.88)",
            borderpad=2,
        )


def _add_2d_angle_arc(
    fig: go.Figure,
    a: np.ndarray,
    b: np.ndarray,
    angle_deg: float,
    color: str = COL_AUX,
) -> None:
    na, nb = float(np.linalg.norm(a)), float(np.linalg.norm(b))
    if na < 1e-9 or nb < 1e-9:
        return
    ang_a = math.atan2(a[1], a[0])
    ang_b = math.atan2(b[1], b[0])
    diff = (ang_b - ang_a + math.pi) % (2 * math.pi) - math.pi
    radius = max(0.45, min(na, nb) * 0.34)
    ts = np.linspace(0.0, diff, 40)
    xs = radius * np.cos(ang_a + ts)
    ys = radius * np.sin(ang_a + ts)
    fig.add_trace(
        go.Scatter(
            x=xs,
            y=ys,
            mode="lines",
            name=f"Angle ({fmt(angle_deg, 1)} deg)",
            line=dict(color=color, width=2.4),
            hoverinfo="skip",
        )
    )
    mid_ang = ang_a + diff / 2.0
    fig.add_annotation(
        x=float(radius * 1.44 * math.cos(mid_ang)),
        y=float(radius * 1.44 * math.sin(mid_ang)),
        text=f"{fmt(angle_deg, 1)} deg",
        showarrow=False,
        font=dict(family="JetBrains Mono, monospace", size=11, color=color),
        bgcolor="rgba(255,255,255,0.92)",
        borderpad=2,
    )


def _add_3d_vector(
    fig: go.Figure,
    start: np.ndarray,
    end: np.ndarray,
    color: str,
    name: str,
    width: float = 5.5,
    dash: str = "solid",
    cone_scale: float = 0.14,
) -> None:
    vec = end - start
    length = float(np.linalg.norm(vec))
    fig.add_trace(
        go.Scatter3d(
            x=[start[0], end[0]],
            y=[start[1], end[1]],
            z=[start[2], end[2]],
            mode="lines+markers",
            name=name,
            line=dict(color=color, width=width, dash=dash),
            marker=dict(size=[3, 4], color=color),
            hovertemplate=f"<b>{name}</b><br>x: %{{x:.3f}}<br>y: %{{y:.3f}}<br>z: %{{z:.3f}}<extra></extra>",
        )
    )
    if length > 1e-6:
        unit = vec / length
        cone_len = min(length * 0.28, max(0.28, cone_scale * max(length, 2.0)))
        fig.add_trace(
            go.Cone(
                x=[end[0]],
                y=[end[1]],
                z=[end[2]],
                u=[unit[0] * cone_len],
                v=[unit[1] * cone_len],
                w=[unit[2] * cone_len],
                anchor="tip",
                sizemode="absolute",
                sizeref=cone_len,
                colorscale=[[0, color], [1, color]],
                showscale=False,
                showlegend=False,
                hoverinfo="skip",
            )
        )


def _add_3d_angle_arc(
    fig: go.Figure,
    a: np.ndarray,
    b: np.ndarray,
    angle_deg: float,
    color: str = COL_AUX,
) -> None:
    na, nb = float(np.linalg.norm(a)), float(np.linalg.norm(b))
    if na < 1e-9 or nb < 1e-9 or angle_deg < 1e-3:
        return
    u = a / na
    b_unit = b / nb
    ortho = b_unit - np.dot(b_unit, u) * u
    n_ortho = float(np.linalg.norm(ortho))
    if n_ortho < 1e-7:
        trial = np.array([1.0, 0.0, 0.0]) if abs(u[0]) < 0.9 else np.array([0.0, 1.0, 0.0])
        ortho = trial - np.dot(trial, u) * u
        n_ortho = float(np.linalg.norm(ortho))
    v = ortho / n_ortho
    rad = math.radians(angle_deg)
    radius = max(0.45, min(na, nb) * 0.34)
    ts = np.linspace(0.0, rad, 36)
    pts = np.array([radius * (math.cos(t) * u + math.sin(t) * v) for t in ts])
    fig.add_trace(
        go.Scatter3d(
            x=pts[:, 0],
            y=pts[:, 1],
            z=pts[:, 2],
            mode="lines",
            name=f"Angle ({fmt(angle_deg, 1)} deg)",
            line=dict(color=color, width=4),
            hoverinfo="skip",
        )
    )


def build_vector_plotly_figure(res: VectorOperationResult) -> go.Figure:
    """Create the styled interactive 2D or 3D Plotly figure for a vector operation."""
    if res.dim == 2:
        return _build_2d_plotly(res)
    return _build_3d_plotly(res)


def _build_2d_plotly(res: VectorOperationResult) -> go.Figure:
    fig = go.Figure()
    zero = np.zeros(2)
    a = res.vec_a
    b = res.vec_b
    op = res.operation

    points: List[np.ndarray] = [a]
    if b is not None:
        points.append(b)
    if res.result_vector is not None:
        points.append(res.result_vector)
    if res.secondary_vector is not None:
        points.append(res.secondary_vector)

    if op == "Vector Addition" and b is not None and res.result_vector is not None:
        r = res.result_vector
        fig.add_trace(
            go.Scatter(
                x=[0, a[0], r[0], b[0], 0],
                y=[0, a[1], r[1], b[1], 0],
                fill="toself",
                fillcolor=COL_FILL,
                line=dict(color="rgba(13, 148, 136, 0.35)", width=1.4, dash="dot"),
                name="Parallelogram span",
                hoverinfo="skip",
            )
        )
        _add_2d_vector(fig, zero, a, COL_A, "Vector A", label_text="A")
        _add_2d_vector(fig, zero, b, COL_B, "Vector B", label_text="B")
        _add_2d_vector(fig, a, r, COL_B, "B (head-to-tail)", width=1.8, dash="dash", show_arrow=False)
        _add_2d_vector(fig, zero, r, COL_RES, "A + B", width=3.8, label_text="A + B")

    elif op == "Vector Subtraction" and b is not None and res.result_vector is not None:
        r = res.result_vector
        neg_b = -b
        points.append(neg_b)
        _add_2d_vector(fig, zero, a, COL_A, "Vector A", label_text="A")
        _add_2d_vector(fig, zero, b, COL_B, "Vector B", label_text="B")
        _add_2d_vector(fig, zero, neg_b, COL_AUX, "-B (reference)", width=2.0, dash="dash", label_text="-B")
        _add_2d_vector(fig, b, a, COL_RES, "Displacement (B -> A)", width=2.0, dash="dot", show_arrow=True)
        _add_2d_vector(fig, zero, r, COL_RES, "A - B", width=3.8, label_text="A - B")

    elif op == "Scalar Multiplication" and res.result_vector is not None:
        r = res.result_vector
        k_str = fmt(res.scalar_k or 0.0)
        norm_a = float(np.linalg.norm(a))
        if norm_a > 1e-9:
            u = a / norm_a
            extent = max(norm_a, float(np.linalg.norm(r)), 2.5) * 1.25
            fig.add_trace(
                go.Scatter(
                    x=[-u[0] * extent, u[0] * extent],
                    y=[-u[1] * extent, u[1] * extent],
                    mode="lines",
                    name="Span(A)",
                    line=dict(color="#CBD5E1", width=1.4, dash="dot"),
                    hoverinfo="skip",
                )
            )
        if float(np.linalg.norm(r)) >= float(np.linalg.norm(a)):
            _add_2d_vector(fig, zero, r, COL_RES, f"{k_str}A (scaled)", width=4.6, label_text=f"{k_str}A")
            _add_2d_vector(fig, zero, a, COL_A, "Vector A", width=2.8, label_text="A")
        else:
            _add_2d_vector(fig, zero, a, COL_A, "Vector A", width=4.4, label_text="A")
            _add_2d_vector(fig, zero, r, COL_RES, f"{k_str}A (scaled)", width=3.0, label_text=f"{k_str}A")

    elif op == "Dot Product" and b is not None:
        _add_2d_vector(fig, zero, a, COL_A, "Vector A", label_text="A")
        _add_2d_vector(fig, zero, b, COL_B, "Vector B", label_text="B")
        if res.angle_deg is not None:
            _add_2d_angle_arc(fig, a, b, res.angle_deg, COL_AUX)
        norm_b_sq = float(np.dot(b, b))
        if norm_b_sq > 1e-12:
            proj = (float(np.dot(a, b)) / norm_b_sq) * b
            points.append(proj)
            fig.add_trace(
                go.Scatter(
                    x=[a[0], proj[0]],
                    y=[a[1], proj[1]],
                    mode="lines",
                    name="Projection drop",
                    line=dict(color=COL_RES, width=1.8, dash="dash"),
                    hoverinfo="skip",
                )
            )
            _add_2d_vector(fig, zero, proj, COL_RES, "Component along B", width=2.8, show_arrow=False)

    elif op == "Vector Magnitude":
        fig.add_trace(
            go.Scatter(
                x=[0, a[0], a[0]],
                y=[0, 0, a[1]],
                mode="lines",
                name="Components (ax, ay)",
                line=dict(color="#94A3B8", width=2.0, dash="dash"),
                hoverinfo="skip",
            )
        )
        _add_2d_vector(fig, zero, a, COL_A, "Vector A", width=4.0, label_text="A")
        if res.secondary_vector is not None:
            _add_2d_vector(fig, zero, res.secondary_vector, COL_RES, "Unit vector a_hat", width=3.0, label_text="a_hat")

    elif op == "Angle Between Two Vectors" and b is not None:
        _add_2d_vector(fig, zero, a, COL_A, "Vector A", label_text="A")
        _add_2d_vector(fig, zero, b, COL_B, "Vector B", label_text="B")
        if res.angle_deg is not None:
            _add_2d_angle_arc(fig, a, b, res.angle_deg, COL_RES)

    elif op == "Vector Projection" and b is not None:
        norm_b = float(np.linalg.norm(b))
        if norm_b > 1e-12 and res.result_vector is not None and res.secondary_vector is not None:
            proj = res.result_vector
            perp = res.secondary_vector
            u = b / norm_b
            ext = max(norm_b, float(np.linalg.norm(proj)), float(np.linalg.norm(a))) * 1.35
            fig.add_trace(
                go.Scatter(
                    x=[-u[0] * ext, u[0] * ext],
                    y=[-u[1] * ext, u[1] * ext],
                    mode="lines",
                    name="Line along B",
                    line=dict(color="#CBD5E1", width=1.5, dash="dot"),
                    hoverinfo="skip",
                )
            )
            fig.add_trace(
                go.Scatter(
                    x=[proj[0], a[0]],
                    y=[proj[1], a[1]],
                    mode="lines",
                    name="Orthogonal A_perp",
                    line=dict(color=COL_AUX, width=2.4, dash="dash"),
                    hoverinfo="skip",
                )
            )
            norm_perp = float(np.linalg.norm(perp))
            if norm_perp > 1e-4:
                sq = min(0.32, norm_perp * 0.25, max(0.18, norm_b * 0.12))
                u_p = perp / norm_perp
                dir_b = -u if float(np.dot(proj, b)) > 0 else u
                p1 = proj + dir_b * sq
                p2 = p1 + u_p * sq
                p3 = proj + u_p * sq
                fig.add_trace(
                    go.Scatter(
                        x=[p1[0], p2[0], p3[0]],
                        y=[p1[1], p2[1], p3[1]],
                        mode="lines",
                        showlegend=False,
                        line=dict(color=COL_AUX, width=1.6),
                        hoverinfo="skip",
                    )
                )
            _add_2d_vector(fig, zero, b, COL_B, "Vector B", width=3.0, label_text="B")
            _add_2d_vector(fig, zero, a, COL_A, "Vector A", width=3.4, label_text="A")
            _add_2d_vector(fig, zero, proj, COL_RES, "proj_B(A)", width=4.2, label_text="proj")
        else:
            _add_2d_vector(fig, zero, a, COL_A, "Vector A", label_text="A")

    xmin, xmax, ymin, ymax = _compute_2d_bounds(points)
    fig.update_layout(
        paper_bgcolor=PAPER_BG,
        plot_bgcolor=PLOT_BG,
        margin=dict(l=46, r=24, t=26, b=46),
        height=470,
        font=dict(family="Plus Jakarta Sans, sans-serif", color=INK_DARK, size=12),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0,
            bgcolor="rgba(255,255,255,0.8)",
            font=dict(size=11),
        ),
        xaxis=dict(
            title="x",
            range=[xmin, xmax],
            gridcolor=GRID_COLOR,
            zeroline=True,
            zerolinecolor=AXIS_COLOR,
            zerolinewidth=1.6,
        ),
        yaxis=dict(
            title="y",
            range=[ymin, ymax],
            scaleanchor="x",
            scaleratio=1,
            gridcolor=GRID_COLOR,
            zeroline=True,
            zerolinecolor=AXIS_COLOR,
            zerolinewidth=1.6,
        ),
    )
    return fig


def _build_3d_plotly(res: VectorOperationResult) -> go.Figure:
    fig = go.Figure()
    zero = np.zeros(3)
    a = res.vec_a
    b = res.vec_b
    op = res.operation

    if op == "Vector Addition" and b is not None and res.result_vector is not None:
        r = res.result_vector
        fig.add_trace(
            go.Mesh3d(
                x=[0, a[0], r[0], b[0]],
                y=[0, a[1], r[1], b[1]],
                z=[0, a[2], r[2], b[2]],
                i=[0, 0],
                j=[1, 2],
                k=[2, 3],
                color=COL_A,
                opacity=0.16,
                name="Parallelogram",
                hoverinfo="skip",
            )
        )
        _add_3d_vector(fig, zero, a, COL_A, "Vector A")
        _add_3d_vector(fig, zero, b, COL_B, "Vector B")
        _add_3d_vector(fig, a, r, COL_B, "B (shifted)", width=2.8, dash="dash")
        _add_3d_vector(fig, zero, r, COL_RES, "A + B", width=6.5)

    elif op == "Vector Subtraction" and b is not None and res.result_vector is not None:
        r = res.result_vector
        _add_3d_vector(fig, zero, a, COL_A, "Vector A")
        _add_3d_vector(fig, zero, b, COL_B, "Vector B")
        _add_3d_vector(fig, zero, -b, COL_AUX, "-B", width=3.2, dash="dash")
        _add_3d_vector(fig, b, a, COL_RES, "Displacement (B -> A)", width=3.0, dash="dot")
        _add_3d_vector(fig, zero, r, COL_RES, "A - B", width=6.5)

    elif op == "Scalar Multiplication" and res.result_vector is not None:
        r = res.result_vector
        k_str = fmt(res.scalar_k or 0.0)
        _add_3d_vector(fig, zero, a, COL_A, "Vector A", width=5.5)
        _add_3d_vector(fig, zero, r, COL_RES, f"{k_str}A (scaled)", width=6.5)

    elif op == "Dot Product" and b is not None:
        _add_3d_vector(fig, zero, a, COL_A, "Vector A")
        _add_3d_vector(fig, zero, b, COL_B, "Vector B")
        if res.angle_deg is not None:
            _add_3d_angle_arc(fig, a, b, res.angle_deg, COL_AUX)
        norm_b_sq = float(np.dot(b, b))
        if norm_b_sq > 1e-12:
            proj = (float(np.dot(a, b)) / norm_b_sq) * b
            fig.add_trace(
                go.Scatter3d(
                    x=[a[0], proj[0]],
                    y=[a[1], proj[1]],
                    z=[a[2], proj[2]],
                    mode="lines",
                    name="Projection drop",
                    line=dict(color=COL_RES, width=3.2, dash="dash"),
                    hoverinfo="skip",
                )
            )
            _add_3d_vector(fig, zero, proj, COL_RES, "Component along B", width=4.5)

    elif op == "Cross Product" and b is not None and res.result_vector is not None:
        r = res.result_vector
        ab_sum = a + b
        fig.add_trace(
            go.Mesh3d(
                x=[0, a[0], ab_sum[0], b[0]],
                y=[0, a[1], ab_sum[1], b[1]],
                z=[0, a[2], ab_sum[2], b[2]],
                i=[0, 0],
                j=[1, 2],
                k=[2, 3],
                color=COL_A,
                opacity=0.22,
                name="Spanned Parallelogram (Area = ||A x B||)",
                hoverinfo="skip",
            )
        )
        fig.add_trace(
            go.Scatter3d(
                x=[0, a[0], ab_sum[0], b[0], 0],
                y=[0, a[1], ab_sum[1], b[1], 0],
                z=[0, a[2], ab_sum[2], b[2], 0],
                mode="lines",
                showlegend=False,
                line=dict(color=COL_A, width=2, dash="dot"),
                hoverinfo="skip",
            )
        )
        _add_3d_vector(fig, zero, a, COL_A, "Vector A", width=5.5)
        _add_3d_vector(fig, zero, b, COL_B, "Vector B", width=5.5)
        _add_3d_vector(fig, zero, r, COL_RES, "A x B (Normal)", width=7.0)

    elif op == "Vector Magnitude":
        fig.add_trace(
            go.Scatter3d(
                x=[0, a[0], a[0], a[0]],
                y=[0, 0, a[1], a[1]],
                z=[0, 0, 0, a[2]],
                mode="lines",
                name="Component path (ax, ay, az)",
                line=dict(color="#94A3B8", width=3.2, dash="dash"),
                hoverinfo="skip",
            )
        )
        _add_3d_vector(fig, zero, a, COL_A, "Vector A", width=6.0)
        if res.secondary_vector is not None:
            _add_3d_vector(fig, zero, res.secondary_vector, COL_RES, "Unit vector a_hat", width=5.5)

    elif op == "Angle Between Two Vectors" and b is not None:
        _add_3d_vector(fig, zero, a, COL_A, "Vector A")
        _add_3d_vector(fig, zero, b, COL_B, "Vector B")
        if res.angle_deg is not None:
            _add_3d_angle_arc(fig, a, b, res.angle_deg, COL_RES)

    elif op == "Vector Projection" and b is not None:
        norm_b = float(np.linalg.norm(b))
        if norm_b > 1e-12 and res.result_vector is not None:
            proj = res.result_vector
            u = b / norm_b
            ext = max(norm_b, float(np.linalg.norm(proj)), float(np.linalg.norm(a))) * 1.3
            fig.add_trace(
                go.Scatter3d(
                    x=[-u[0] * ext, u[0] * ext],
                    y=[-u[1] * ext, u[1] * ext],
                    z=[-u[2] * ext, u[2] * ext],
                    mode="lines",
                    name="Span(B)",
                    line=dict(color="#CBD5E1", width=2.5, dash="dot"),
                    hoverinfo="skip",
                )
            )
            fig.add_trace(
                go.Scatter3d(
                    x=[proj[0], a[0]],
                    y=[proj[1], a[1]],
                    z=[proj[2], a[2]],
                    mode="lines",
                    name="Orthogonal A_perp",
                    line=dict(color=COL_AUX, width=4.0, dash="dash"),
                    hoverinfo="skip",
                )
            )
            _add_3d_vector(fig, zero, b, COL_B, "Vector B", width=5.0)
            _add_3d_vector(fig, zero, a, COL_A, "Vector A", width=5.5)
            _add_3d_vector(fig, zero, proj, COL_RES, "proj_B(A)", width=6.8)
        else:
            _add_3d_vector(fig, zero, a, COL_A, "Vector A")

    fig.add_trace(
        go.Scatter3d(
            x=[0],
            y=[0],
            z=[0],
            mode="markers",
            name="Origin (0, 0, 0)",
            marker=dict(size=4.5, color=INK_DARK),
            showlegend=False,
        )
    )

    fig.update_layout(
        paper_bgcolor=PAPER_BG,
        margin=dict(l=12, r=12, t=42, b=28),
        height=515,
        font=dict(family="Plus Jakarta Sans, sans-serif", color=INK_DARK, size=12),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0,
            bgcolor="rgba(255,255,255,0.85)",
            font=dict(size=11),
        ),
        scene=dict(
            aspectmode="data",
            bgcolor=PLOT_BG,
            xaxis=dict(title="X", backgroundcolor=PLOT_BG, gridcolor=GRID_COLOR, zerolinecolor=AXIS_COLOR),
            yaxis=dict(title="Y", backgroundcolor=PLOT_BG, gridcolor=GRID_COLOR, zerolinecolor=AXIS_COLOR),
            zaxis=dict(title="Z", backgroundcolor=PLOT_BG, gridcolor=GRID_COLOR, zerolinecolor=AXIS_COLOR),
            camera=dict(eye=dict(x=1.72, y=1.60, z=1.25)),
        ),
    )
    return fig


def render_vector_matplotlib_png(res: VectorOperationResult) -> bytes:
    """Render a crisp static PNG of the vector visualization for PDF export."""
    fig = plt.figure(figsize=(6.4, 4.4), dpi=170, facecolor="#FFFFFF")
    a = res.vec_a
    b = res.vec_b

    if res.dim == 2:
        ax = fig.add_subplot(111, facecolor=PLOT_BG)
        pts = [a]
        if b is not None:
            pts.append(b)
        if res.result_vector is not None:
            pts.append(res.result_vector)
        if res.secondary_vector is not None:
            pts.append(res.secondary_vector)
        xmin, xmax, ymin, ymax = _compute_2d_bounds(pts)

        ax.axhline(0, color=AXIS_COLOR, linewidth=1.0)
        ax.axvline(0, color=AXIS_COLOR, linewidth=1.0)
        ax.grid(True, color=GRID_COLOR, linewidth=0.7)

        def arrow2d(st: np.ndarray, en: np.ndarray, col: str, lbl: str, ls: str = "-", lw: float = 2.0) -> None:
            dv = en - st
            if np.linalg.norm(dv) < 1e-9:
                return
            ax.annotate(
                "",
                xy=(en[0], en[1]),
                xytext=(st[0], st[1]),
                arrowprops=dict(arrowstyle="-|>,head_width=0.32,head_length=0.55", color=col, lw=lw, ls=ls),
            )
            ax.plot([], [], color=col, lw=lw, ls=ls, label=lbl)

        if res.operation == "Vector Addition" and b is not None and res.result_vector is not None:
            r = res.result_vector
            ax.fill([0, a[0], r[0], b[0]], [0, a[1], r[1], b[1]], color=COL_A, alpha=0.11)
            arrow2d(np.zeros(2), a, COL_A, "A")
            arrow2d(np.zeros(2), b, COL_B, "B")
            arrow2d(np.zeros(2), r, COL_RES, "A + B", lw=2.5)
        elif res.operation == "Vector Subtraction" and b is not None and res.result_vector is not None:
            arrow2d(np.zeros(2), a, COL_A, "A")
            arrow2d(np.zeros(2), b, COL_B, "B")
            arrow2d(np.zeros(2), -b, COL_AUX, "-B", ls="--", lw=1.5)
            arrow2d(np.zeros(2), res.result_vector, COL_RES, "A - B", lw=2.5)
        elif res.operation == "Scalar Multiplication" and res.result_vector is not None:
            arrow2d(np.zeros(2), a, COL_A, "A")
            arrow2d(np.zeros(2), res.result_vector, COL_RES, f"{fmt(res.scalar_k or 0.0)}A", lw=2.5)
        elif res.operation == "Vector Magnitude":
            ax.plot([0, a[0], a[0]], [0, 0, a[1]], color="#94A3B8", ls="--", lw=1.2)
            arrow2d(np.zeros(2), a, COL_A, "A", lw=2.4)
            if res.secondary_vector is not None:
                arrow2d(np.zeros(2), res.secondary_vector, COL_RES, "Unit a_hat", lw=2.0)
        elif res.operation == "Vector Projection" and b is not None and res.result_vector is not None:
            proj = res.result_vector
            ax.plot([proj[0], a[0]], [proj[1], a[1]], color=COL_AUX, ls="--", lw=1.6, label="A_perp")
            arrow2d(np.zeros(2), b, COL_B, "B")
            arrow2d(np.zeros(2), a, COL_A, "A")
            arrow2d(np.zeros(2), proj, COL_RES, "proj_B(A)", lw=2.5)
        else:
            arrow2d(np.zeros(2), a, COL_A, "A")
            if b is not None:
                arrow2d(np.zeros(2), b, COL_B, "B")

        ax.set_xlim(xmin, xmax)
        ax.set_ylim(ymin, ymax)
        ax.set_aspect("equal", adjustable="box")
        ax.set_xlabel("x", fontsize=9, color=INK_DARK)
        ax.set_ylabel("y", fontsize=9, color=INK_DARK)
        ax.set_title(f"{res.operation} (2D)", fontsize=10, fontweight="bold", color=INK_DARK, pad=8)
        ax.legend(loc="upper right", fontsize=8, frameon=True, facecolor="#FFFFFF", edgecolor=GRID_COLOR)
    else:
        ax = fig.add_subplot(111, projection="3d", facecolor=PLOT_BG)

        def arrow3d(st: np.ndarray, en: np.ndarray, col: str, lbl: str, lw: float = 2.2) -> None:
            dv = en - st
            if np.linalg.norm(dv) < 1e-9:
                return
            ax.quiver(st[0], st[1], st[2], dv[0], dv[1], dv[2], color=col, linewidth=lw, arrow_length_ratio=0.14)
            ax.plot([], [], color=col, lw=lw, label=lbl)

        pts = [np.zeros(3), a]
        if b is not None:
            pts.append(b)
        if res.result_vector is not None:
            pts.append(res.result_vector)
        if res.secondary_vector is not None:
            pts.append(res.secondary_vector)

        if res.operation == "Cross Product" and b is not None and res.result_vector is not None:
            ab = a + b
            pts.append(ab)
            poly = Poly3DCollection([[np.zeros(3), a, ab, b]], alpha=0.18, facecolor=COL_A, edgecolor=COL_A)
            ax.add_collection3d(poly)
            arrow3d(np.zeros(3), a, COL_A, "A")
            arrow3d(np.zeros(3), b, COL_B, "B")
            arrow3d(np.zeros(3), res.result_vector, COL_RES, "A x B", lw=2.6)
        elif res.operation == "Vector Addition" and b is not None and res.result_vector is not None:
            arrow3d(np.zeros(3), a, COL_A, "A")
            arrow3d(np.zeros(3), b, COL_B, "B")
            arrow3d(np.zeros(3), res.result_vector, COL_RES, "A + B", lw=2.6)
        elif res.operation == "Vector Subtraction" and b is not None and res.result_vector is not None:
            arrow3d(np.zeros(3), a, COL_A, "A")
            arrow3d(np.zeros(3), b, COL_B, "B")
            arrow3d(np.zeros(3), res.result_vector, COL_RES, "A - B", lw=2.6)
        elif res.operation == "Scalar Multiplication" and res.result_vector is not None:
            arrow3d(np.zeros(3), a, COL_A, "A")
            arrow3d(np.zeros(3), res.result_vector, COL_RES, f"{fmt(res.scalar_k or 0.0)}A", lw=2.6)
        elif res.operation == "Vector Projection" and b is not None and res.result_vector is not None:
            proj = res.result_vector
            ax.plot([proj[0], a[0]], [proj[1], a[1]], [proj[2], a[2]], color=COL_AUX, ls="--", lw=1.6, label="A_perp")
            arrow3d(np.zeros(3), b, COL_B, "B")
            arrow3d(np.zeros(3), a, COL_A, "A")
            arrow3d(np.zeros(3), proj, COL_RES, "proj_B(A)", lw=2.6)
        else:
            arrow3d(np.zeros(3), a, COL_A, "A")
            if b is not None:
                arrow3d(np.zeros(3), b, COL_B, "B")
            if res.secondary_vector is not None:
                arrow3d(np.zeros(3), res.secondary_vector, COL_RES, "Unit a_hat")

        arr_pts = np.vstack(pts)
        lim = max(2.2, float(np.max(np.abs(arr_pts))) * 1.2)
        ax.set_xlim(-lim, lim)
        ax.set_ylim(-lim, lim)
        ax.set_zlim(-lim, lim)
        ax.set_xlabel("X", fontsize=8)
        ax.set_ylabel("Y", fontsize=8)
        ax.set_zlabel("Z", fontsize=8)
        ax.set_title(f"{res.operation} (3D)", fontsize=10, fontweight="bold", color=INK_DARK, pad=6)
        ax.legend(loc="upper right", fontsize=8, frameon=True, facecolor="#FFFFFF")

    buf = BytesIO()
    fig.tight_layout()
    fig.savefig(buf, format="png", dpi=170)
    plt.close(fig)
    return buf.getvalue()
