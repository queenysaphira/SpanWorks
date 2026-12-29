"""
SpanWorks — Linear Algebra Computation & Transformation Tool
Main Streamlit application entry point.
"""

from __future__ import annotations

from html import escape
import streamlit as st

from config import APP_INFO, format_group_meta
from src.styles import inject_styles, render_html
from src.pages.home import render_home
from src.pages.vectors import render_vectors_page
from src.pages.transforms import render_transforms_page


st.set_page_config(
    page_title=f"{APP_INFO['name']} | {APP_INFO['course']}",
    layout="wide",
    initial_sidebar_state="collapsed",
)

inject_styles()

if "active_page" not in st.session_state:
    st.session_state["active_page"] = "home"


def navigate_to(page_id: str) -> None:
    st.session_state["active_page"] = page_id


BRAND_SVG = (
    '<svg width="34" height="34" viewBox="0 0 36 36" fill="none" xmlns="http://www.w3.org/2000/svg">'
    '<rect width="36" height="36" rx="8" fill="#0F172A"/>'
    '<path d="M9 26H27" stroke="#475569" stroke-width="1.4" stroke-dasharray="2 2"/>'
    '<path d="M10 27V9" stroke="#475569" stroke-width="1.4" stroke-dasharray="2 2"/>'
    '<path d="M10 26L25 18" stroke="#2DD4BF" stroke-width="2.4" stroke-linecap="round"/>'
    '<path d="M10 26L17 10" stroke="#60A5FA" stroke-width="2.4" stroke-linecap="round"/>'
    '<circle cx="25" cy="18" r="2.2" fill="#2DD4BF"/>'
    '<circle cx="17" cy="10" r="2.2" fill="#60A5FA"/>'
    '<circle cx="10" cy="26" r="2.3" fill="#FB923C"/>'
    '</svg>'
)

# Clean academic header
render_html(
    f"""
    <div class="studio-topbar">
        <div class="brand-lockup">
            {BRAND_SVG}
            <div>
                <div class="brand-wordmark">{escape(APP_INFO['name'])}</div>
                <div class="brand-sub">{escape(APP_INFO['tagline'])}</div>
            </div>
        </div>
        <div class="topbar-meta">
            {escape(APP_INFO['course'])} &middot; {escape(APP_INFO['institution'])}
        </div>
    </div>
    """
)

# Unified segmented navigation bar
nav_items = [
    ("home", "Overview"),
    ("vectors", "01  Vector Operations and Visualization"),
    ("transforms", "02  Geometric Transformations"),
]
active = st.session_state["active_page"]

with st.container(border=True, key="nav_shell"):
    nav_cols = st.columns([0.19, 0.43, 0.38], gap="small")
    for col, (page_id, label) in zip(nav_cols, nav_items):
        col.button(
            label,
            key=f"nav_{page_id}",
            type="primary" if active == page_id else "secondary",
            width="stretch",
            on_click=navigate_to,
            args=(page_id,),
        )

# Render active page
if active == "vectors":
    render_vectors_page()
elif active == "transforms":
    render_transforms_page()
else:
    render_home(navigate_to)

# Clean footer
render_html(
    f"""
    <div class="site-footer">
        <span>{escape(APP_INFO['name'])} &mdash; {escape(APP_INFO['course'])} Final Project ({escape(APP_INFO['academic_term'])})</span>
        <span>{escape(format_group_meta())} &middot; {escape(APP_INFO['institution'])}</span>
    </div>
    """
)
