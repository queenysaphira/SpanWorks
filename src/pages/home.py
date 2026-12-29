"""
Overview landing page for SpanWorks.
Features a restrained dark-slate hero with live interactive 3D plot,
clean module cards, and the project team roster.
"""

from __future__ import annotations

import os
from html import escape
import streamlit as st

from config import APP_INFO, TEAM_MEMBERS, TeamMember, format_group_meta
from src.styles import render_html
from src.vector_math import OPERATIONS
from src.vector_plots import build_hero_3d_showcase
from src.transform_engine import TRANSFORMATIONS


VECTOR_ICON_SVG = (
    '<svg width="30" height="30" viewBox="0 0 34 34" fill="none" xmlns="http://www.w3.org/2000/svg">'
    '<path d="M5 28H29" stroke="#CBD5E1" stroke-width="1.4"/>'
    '<path d="M6 29V5" stroke="#CBD5E1" stroke-width="1.4"/>'
    '<path d="M6 28L18 19L27 10" stroke="#0D9488" stroke-width="1.4" stroke-dasharray="3 2"/>'
    '<path d="M6 28L25 22" stroke="#0D9488" stroke-width="2.2" stroke-linecap="round"/>'
    '<path d="M6 28L15 9" stroke="#2563EB" stroke-width="2.2" stroke-linecap="round"/>'
    '<path d="M6 28L27 10" stroke="#EA580C" stroke-width="2.3" stroke-linecap="round"/>'
    '<circle cx="27" cy="10" r="2.2" fill="#EA580C"/>'
    '</svg>'
)

MATRIX_ICON_SVG = (
    '<svg width="30" height="30" viewBox="0 0 34 34" fill="none" xmlns="http://www.w3.org/2000/svg">'
    '<rect x="6" y="10" width="14" height="14" rx="1.5" stroke="#94A3B8" stroke-width="1.5" stroke-dasharray="3 2"/>'
    '<polygon points="11,8 27,11 23,26 7,23" fill="rgba(13,148,136,0.16)" stroke="#0D9488" stroke-width="2"/>'
    '<circle cx="11" cy="8" r="2" fill="#0D9488"/>'
    '<circle cx="27" cy="11" r="2" fill="#EA580C"/>'
    '<circle cx="23" cy="26" r="2" fill="#0D9488"/>'
    '<circle cx="7" cy="23" r="2" fill="#2563EB"/>'
    '</svg>'
)


def _initials(name: str) -> str:
    parts = [p for p in name.replace("(", " ").replace(")", " ").split() if p and p[0].isalpha()]
    if not parts:
        return "SW"
    if len(parts) == 1:
        return parts[0][:2].upper()
    return (parts[0][0] + parts[1][0]).upper()


def _render_team_card(member: TeamMember) -> None:
    role_html = f'<div class="team-role">{escape(member.role)}</div>' if member.role else ""
    if member.photo_path and os.path.exists(member.photo_path):
        with st.container(border=True):
            st.image(member.photo_path, width=64)
            render_html(
                f"""
                <div class="team-name" style="margin-bottom:{'0.15rem' if member.role else '0.7rem'};">{escape(member.name)}</div>
                {role_html}
                <div class="team-meta-row"><span class="team-meta-key">Student ID</span><span class="team-meta-val">{escape(member.student_id)}</span></div>
                <div class="team-meta-row"><span class="team-meta-key">Major</span><span class="team-meta-val">{escape(member.major)}</span></div>
                <div class="team-meta-row"><span class="team-meta-key">Batch / Class</span><span class="team-meta-val">{escape(member.batch)} &middot; {escape(member.class_name)}</span></div>
                """
            )
    else:
        render_html(
            f"""
            <div class="team-card">
                <div class="team-top">
                    <div class="team-avatar-initials">{escape(_initials(member.name))}</div>
                    <div>
                        <div class="team-name">{escape(member.name)}</div>
                        {role_html}
                    </div>
                </div>
                <div class="team-meta-row"><span class="team-meta-key">Student ID</span><span class="team-meta-val">{escape(member.student_id)}</span></div>
                <div class="team-meta-row"><span class="team-meta-key">Major</span><span class="team-meta-val">{escape(member.major)}</span></div>
                <div class="team-meta-row"><span class="team-meta-key">Batch / Class</span><span class="team-meta-val">{escape(member.batch)} &middot; {escape(member.class_name)}</span></div>
            </div>
            """
        )


def render_home(navigate_callback) -> None:
    """Render the clean Overview page with interactive 3D hero visual."""
    with st.container(border=True, key="hero_obsidian"):
        h_left, h_right = st.columns([0.54, 0.46], gap="large", vertical_alignment="center")

        with h_left:
            render_html(
                f"""
                <div class="hero-kicker">
                    {escape(APP_INFO['course'])} Final Project &mdash; {escape(APP_INFO['institution'])}
                </div>
                <h1 class="hero-title">
                    Interactive Vector &amp; Matrix Transformation Lab
                </h1>
                <p class="hero-desc" style="margin-bottom:0;">
                    {escape(APP_INFO['short_description'])} Inspect step-by-step formulas,
                    algebraic checks, and exact 3x3 homogeneous transformation matrices in real time.
                </p>
                """
            )

        with h_right:
            hero_fig = build_hero_3d_showcase()
            st.plotly_chart(
                hero_fig,
                width="stretch",
                config={"displayModeBar": False},
            )
            render_html(
                '<div class="hero-canvas-caption">Drag to rotate 3D cross-product preview</div>'
            )

    # Two Module Cards (clean structured list, zero pill soup)
    col_left, col_right = st.columns(2, gap="large")

    with col_left:
        with st.container(border=True):
            op_items = "".join(
                f'<div class="feature-list-item">&bull;&nbsp; {escape(op)}</div>'
                for op in OPERATIONS
            )
            render_html(
                f"""
                <div class="module-header-flex">
                    <div>
                        <div class="section-kicker">Menu 01</div>
                        <div class="card-title">Vector Operations and Visualization</div>
                    </div>
                    <div class="module-svg-box">{VECTOR_ICON_SVG}</div>
                </div>
                <p class="module-desc">
                    Compute operations in 2D and 3D with equal-scale interactive graphs, step-by-step
                    derivations, algebraic verification checks, and printable A4 PDF calculation sheets.
                </p>
                <div class="feature-list-grid">{op_items}</div>
                """
            )
            st.button(
                "Go to Vector Operations and Visualization",
                key="home_btn_vectors",
                type="primary",
                width="stretch",
                on_click=navigate_callback,
                args=("vectors",),
            )

    with col_right:
        with st.container(border=True):
            tr_list = list(TRANSFORMATIONS) + ["Composite Pipeline (Chained)"]
            tr_items = "".join(
                f'<div class="feature-list-item">&bull;&nbsp; {escape(t)}</div>'
                for t in tr_list
            )
            render_html(
                f"""
                <div class="module-header-flex">
                    <div>
                        <div class="section-kicker">Menu 02</div>
                        <div class="card-title">Geometric Transformations</div>
                    </div>
                    <div class="module-svg-box">{MATRIX_ICON_SVG}</div>
                </div>
                <p class="module-desc">
                    Upload an image or select a sample plate to apply single or chained 3x3 homogeneous
                    matrices with non-cropping rendering, determinant metrics, and coordinate-plane plots.
                </p>
                <div class="feature-list-grid">{tr_items}</div>
                """
            )
            st.button(
                "Go to Geometric Transformations",
                key="home_btn_transforms",
                type="primary",
                width="stretch",
                on_click=navigate_callback,
                args=("transforms",),
            )

    render_html("<div style='height:1.15rem;'></div>")

    # Project team roster
    render_html(
        f"""
        <div class="page-header-strip" style="margin-bottom:0.8rem;">
            <div class="section-kicker">Project Team</div>
            <h2 style="font-size:1.42rem; margin:0;">
                {escape(format_group_meta())}
            </h2>
        </div>
        """
    )

    cols_per_row = min(3, max(1, len(TEAM_MEMBERS)))
    for start in range(0, len(TEAM_MEMBERS), cols_per_row):
        row_members = TEAM_MEMBERS[start : start + cols_per_row]
        cols = st.columns(cols_per_row, gap="medium")
        for col, member in zip(cols, row_members):
            with col:
                _render_team_card(member)
