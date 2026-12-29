"""
Clean, restrained CSS styling for SpanWorks.
Focused on typography, clear spatial hierarchy, and functional visual cues
without decorative pill clutter or gimmicky gradients.
"""

from __future__ import annotations

import streamlit as st


CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;600&family=Plus+Jakarta+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');

:root {
    --bg-canvas: #F4F6F8;
    --bg-card: #FFFFFF;
    --bg-well: #F8FAFC;
    --bg-obsidian: #0F172A;
    --border-soft: #E2E8F0;
    --border-mid: #CBD5E1;
    --ink-strong: #0F172A;
    --ink-body: #334155;
    --ink-muted: #64748B;
    --teal: #0D9488;
    --teal-dark: #0F766E;
    --teal-soft: #F0FDFA;
    --teal-border: #99F6E4;
    --cobalt: #2563EB;
    --coral: #EA580C;
    --coral-soft: #FFF7ED;
    --shadow-card: 0 1px 2px rgba(15, 23, 42, 0.04), 0 6px 18px -12px rgba(15, 23, 42, 0.1);
}

html, body, [data-testid="stAppViewContainer"] {
    background-color: var(--bg-canvas) !important;
    color: var(--ink-strong) !important;
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
    -webkit-font-smoothing: antialiased;
}

[data-testid="stHeader"] {
    background-color: transparent !important;
    border-bottom: none !important;
}

[data-testid="stSidebar"],
[data-testid="collapsedControl"],
#MainMenu,
footer {
    display: none !important;
}

.block-container {
    max-width: 1260px !important;
    padding-top: 3.35rem !important;
    padding-bottom: 3.5rem !important;
    padding-left: 2rem !important;
    padding-right: 2rem !important;
}

h1, h2, h3 {
    font-family: 'Space Grotesk', sans-serif !important;
    color: var(--ink-strong) !important;
    letter-spacing: -0.025em;
}

.mono {
    font-family: 'JetBrains Mono', monospace !important;
    font-variant-numeric: tabular-nums;
}

/* Minimal, authentic top bar (plain academic metadata, zero floating pill soup) */
.studio-topbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0.25rem 0 0.9rem 0;
    flex-wrap: wrap;
    gap: 0.75rem;
}

.brand-lockup {
    display: flex;
    align-items: center;
    gap: 0.72rem;
}

.brand-wordmark {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.38rem;
    font-weight: 700;
    letter-spacing: -0.02em;
    color: var(--ink-strong);
    line-height: 1.05;
}

.brand-sub {
    font-size: 0.78rem;
    color: var(--ink-muted);
    margin-top: 2px;
}

.topbar-meta {
    font-size: 0.82rem;
    font-weight: 500;
    color: var(--ink-muted);
}

/* Segmented navigation bar */
.st-key-nav_shell {
    background: var(--bg-card) !important;
    border: 1px solid var(--border-soft) !important;
    border-radius: 12px !important;
    padding: 0.38rem 0.45rem !important;
    box-shadow: var(--shadow-card) !important;
    margin-bottom: 1.15rem !important;
}

.st-key-nav_shell .stButton > button {
    border-radius: 9px !important;
    padding: 0.5rem 0.9rem !important;
    font-size: 0.88rem !important;
    font-weight: 600 !important;
    min-height: 2.5rem !important;
}

.st-key-nav_shell .stButton > button[kind="primary"],
.st-key-nav_shell .stButton > button[data-testid="stBaseButton-primary"] {
    background: var(--bg-obsidian) !important;
    border: 1px solid var(--bg-obsidian) !important;
    color: #FFFFFF !important;
}

.st-key-nav_shell .stButton > button[kind="secondary"],
.st-key-nav_shell .stButton > button[data-testid="stBaseButton-secondary"] {
    background: transparent !important;
    border: 1px solid transparent !important;
    color: var(--ink-muted) !important;
    box-shadow: none !important;
}

.st-key-nav_shell .stButton > button[kind="secondary"]:hover,
.st-key-nav_shell .stButton > button[data-testid="stBaseButton-secondary"]:hover {
    background: var(--bg-well) !important;
    color: var(--ink-strong) !important;
    border-color: var(--border-soft) !important;
}

/* Dark Slate Hero Card on Overview (restrained, zero vanity counters or glowing badges) */
.st-key-hero_obsidian {
    background-color: var(--bg-obsidian) !important;
    background-image:
        linear-gradient(rgba(148, 163, 184, 0.06) 1px, transparent 1px),
        linear-gradient(90deg, rgba(148, 163, 184, 0.06) 1px, transparent 1px) !important;
    background-size: 32px 32px !important;
    border: 1px solid #1E293B !important;
    border-radius: 16px !important;
    padding: 1.65rem 1.85rem !important;
    box-shadow: 0 18px 38px -22px rgba(15, 23, 42, 0.52) !important;
    margin-bottom: 1.3rem !important;
}

.hero-kicker {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.74rem;
    font-weight: 500;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #94A3B8;
    margin-bottom: 0.65rem;
}

.hero-title {
    font-family: 'Space Grotesk', sans-serif !important;
    font-size: 2.35rem !important;
    font-weight: 700 !important;
    line-height: 1.14 !important;
    letter-spacing: -0.025em !important;
    color: #F8FAFC !important;
    margin: 0 0 0.85rem 0 !important;
}

.hero-desc {
    font-size: 0.96rem;
    line-height: 1.64;
    color: #CBD5E1;
    max-width: 52ch;
    margin-bottom: 1.5rem;
}

.hero-canvas-caption {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.69rem;
    color: #94A3B8;
    text-align: center;
    margin-top: 0.35rem;
    letter-spacing: 0.04em;
}

.st-key-hero_obsidian .stButton > button[kind="primary"],
.st-key-hero_obsidian .stButton > button[data-testid="stBaseButton-primary"] {
    background: var(--teal) !important;
    border: 1px solid var(--teal) !important;
    color: #FFFFFF !important;
    border-radius: 9px !important;
    font-weight: 600 !important;
    padding: 0.56rem 1rem !important;
}

.st-key-hero_obsidian .stButton > button[kind="primary"]:hover,
.st-key-hero_obsidian .stButton > button[data-testid="stBaseButton-primary"]:hover {
    background: #0F766E !important;
    border-color: #0F766E !important;
}

.st-key-hero_obsidian .stButton > button[kind="secondary"],
.st-key-hero_obsidian .stButton > button[data-testid="stBaseButton-secondary"] {
    background: rgba(30, 41, 59, 0.85) !important;
    border: 1px solid rgba(148, 163, 184, 0.3) !important;
    color: #F8FAFC !important;
    border-radius: 9px !important;
    font-weight: 600 !important;
    padding: 0.56rem 1rem !important;
}

.st-key-hero_obsidian .stButton > button[kind="secondary"]:hover,
.st-key-hero_obsidian .stButton > button[data-testid="stBaseButton-secondary"]:hover {
    background: rgba(51, 65, 85, 0.95) !important;
    border-color: #94A3B8 !important;
    color: #FFFFFF !important;
}

.st-key-hero_obsidian [data-testid="stPlotlyChart"] {
    border-radius: 10px;
    overflow: hidden;
    border: 1px solid rgba(148, 163, 184, 0.16);
}

/* Standard Cards */
[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: var(--bg-card) !important;
    border: 1px solid var(--border-soft) !important;
    border-radius: 12px !important;
    box-shadow: var(--shadow-card) !important;
}

/* Section Headers */
.page-header-strip {
    margin-bottom: 1rem;
    padding: 0.1rem 0.05rem;
}

.section-kicker {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.09em;
    text-transform: uppercase;
    color: var(--teal-dark);
    margin-bottom: 0.22rem;
}

.page-title {
    font-family: 'Space Grotesk', sans-serif !important;
    font-size: 1.85rem !important;
    font-weight: 700 !important;
    line-height: 1.16 !important;
    color: var(--ink-strong) !important;
    margin: 0 0 0.28rem 0 !important;
}

.page-lead {
    font-size: 0.92rem;
    line-height: 1.55;
    color: var(--ink-muted);
    max-width: 72ch;
    margin: 0;
}

.card-label {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.71rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: var(--ink-muted);
    margin-bottom: 0.5rem;
    display: flex;
    align-items: center;
    gap: 0.45rem;
}

/* Functional plot-legend indicators ONLY (matching arrow colors in graph) */
.dot-teal { width: 8px; height: 8px; border-radius: 50%; background: var(--teal); display: inline-block; }
.dot-cobalt { width: 8px; height: 8px; border-radius: 50%; background: var(--cobalt); display: inline-block; }
.dot-coral { width: 8px; height: 8px; border-radius: 50%; background: var(--coral); display: inline-block; }

.card-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.22rem;
    font-weight: 700;
    color: var(--ink-strong);
    margin: 0 0 0.35rem 0;
}

/* Clean module cards on Home (structured text list instead of pill soup) */
.module-header-flex {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 1rem;
    margin-bottom: 0.55rem;
}

.module-svg-box {
    flex-shrink: 0;
    width: 52px;
    height: 52px;
    border-radius: 10px;
    background: var(--bg-well);
    border: 1px solid var(--border-soft);
    display: flex;
    align-items: center;
    justify-content: center;
}

.module-desc {
    font-size: 0.9rem;
    color: var(--ink-body);
    line-height: 1.56;
    margin: 0 0 0.85rem 0;
    min-height: 4.3rem;
}

.feature-list-grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 0.35rem 1rem;
    padding: 0.75rem 0.9rem;
    background: var(--bg-well);
    border: 1px solid var(--border-soft);
    border-radius: 8px;
    margin-bottom: 1rem;
    min-height: 118px;
    align-content: start;
}

.feature-list-item {
    font-size: 0.82rem;
    color: var(--ink-body);
    line-height: 1.45;
}

/* Uniform neutral KPI metric strips (no rainbow stripes) */
.metric-strip {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(155px, 1fr));
    gap: 0.65rem;
    margin: 0.7rem 0 1rem 0;
}

.metric-strip-3 {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 0.6rem;
    margin: 0.7rem 0 0.2rem 0;
}

.metric-box {
    background: var(--bg-well);
    border: 1px solid var(--border-soft);
    border-radius: 8px;
    padding: 0.72rem 0.88rem;
}

.metric-box-label {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.67rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.07em;
    color: var(--ink-muted);
    margin-bottom: 0.25rem;
}

.metric-box-value {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.98rem;
    font-weight: 600;
    color: var(--ink-strong);
    word-break: break-word;
}

.metric-strip-3 .metric-box-value {
    font-size: 0.88rem;
}

/* Formula & Result Wells */
div[class*="st-key-formula_well"] {
    background-color: var(--bg-well) !important;
    border: 1px solid var(--border-soft) !important;
    border-radius: 10px !important;
    box-shadow: none !important;
}

div[class*="st-key-emerald_result"] {
    background: var(--teal-soft) !important;
    border: 1px solid var(--teal-border) !important;
    border-left: 3.5px solid var(--teal) !important;
    border-radius: 10px !important;
    box-shadow: none !important;
}

div[class*="st-key-image_mat"] {
    background: #F1F5F9 !important;
    border: 1px solid var(--border-soft) !important;
    border-radius: 10px !important;
    padding: 0.6rem !important;
    box-shadow: none !important;
}

/* Verification checks */
.check-row {
    display: flex;
    align-items: flex-start;
    gap: 0.68rem;
    padding: 0.58rem 0.8rem;
    background: var(--bg-well);
    border: 1px solid var(--border-soft);
    border-radius: 8px;
    margin-bottom: 0.45rem;
    font-size: 0.86rem;
}

.check-tag-pass {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.66rem;
    font-weight: 600;
    color: var(--teal-dark);
    background: var(--teal-soft);
    border: 1px solid var(--teal-border);
    border-radius: 4px;
    padding: 0.14rem 0.44rem;
    white-space: nowrap;
}

.check-tag-note {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.66rem;
    font-weight: 600;
    color: #C2410C;
    background: var(--coral-soft);
    border: 1px solid #FDBA74;
    border-radius: 4px;
    padding: 0.14rem 0.44rem;
    white-space: nowrap;
}

/* Numbered step walkthrough */
.step-item {
    display: flex;
    align-items: flex-start;
    gap: 0.65rem;
    padding: 0.42rem 0;
    border-bottom: 1px solid #F1F5F9;
    font-size: 0.88rem;
    color: var(--ink-body);
    line-height: 1.5;
}

.step-item:last-child {
    border-bottom: none;
}

.step-num {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    font-weight: 600;
    color: var(--teal-dark);
    flex-shrink: 0;
    margin-top: 2px;
}

/* Team cards */
.team-card {
    background: var(--bg-card);
    border: 1px solid var(--border-soft);
    border-radius: 12px;
    padding: 1.2rem 1.3rem;
    box-shadow: var(--shadow-card);
    height: 100%;
}

.team-top {
    display: flex;
    align-items: center;
    gap: 0.85rem;
    margin-bottom: 0.9rem;
}

.team-avatar-initials {
    width: 44px;
    height: 44px;
    border-radius: 10px;
    background: var(--bg-obsidian);
    color: #F8FAFC;
    font-family: 'JetBrains Mono', monospace;
    font-weight: 600;
    font-size: 0.92rem;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
}

.team-name {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.06rem;
    font-weight: 700;
    color: var(--ink-strong);
    line-height: 1.22;
}

.team-role {
    font-size: 0.8rem;
    color: var(--ink-muted);
    margin-top: 2px;
}

.team-meta-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 0.4rem 0;
    border-top: 1px solid #F1F5F9;
    font-size: 0.8rem;
    gap: 0.5rem;
}

.team-meta-key {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.69rem;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: var(--ink-muted);
}

.team-meta-val {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.8rem;
    font-weight: 500;
    color: var(--ink-strong);
    text-align: right;
    word-break: break-all;
}

/* Global buttons */
.stButton > button,
.stDownloadButton > button {
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    font-weight: 600 !important;
    border-radius: 8px !important;
    transition: all 0.15s ease !important;
}

.stButton > button[kind="primary"],
.stButton > button[data-testid="stBaseButton-primary"] {
    background-color: var(--teal) !important;
    border: 1px solid var(--teal) !important;
    color: #FFFFFF !important;
}

.stButton > button[kind="primary"]:hover,
.stButton > button[data-testid="stBaseButton-primary"]:hover {
    background-color: var(--teal-dark) !important;
    border-color: var(--teal-dark) !important;
}

.stButton > button[kind="secondary"],
.stButton > button[data-testid="stBaseButton-secondary"],
.stDownloadButton > button {
    background-color: var(--bg-card) !important;
    border: 1px solid var(--border-mid) !important;
    color: var(--ink-strong) !important;
}

.stButton > button[kind="secondary"]:hover,
.stButton > button[data-testid="stBaseButton-secondary"]:hover,
.stDownloadButton > button:hover {
    border-color: var(--teal) !important;
    color: var(--teal-dark) !important;
    background-color: var(--teal-soft) !important;
}

[data-testid="stFileUploaderDropzone"] {
    background: var(--bg-well) !important;
    border: 1.5px dashed var(--border-mid) !important;
    border-radius: 10px !important;
}

[data-testid="stFileUploaderDropzone"]:hover {
    border-color: var(--teal) !important;
    background: var(--teal-soft) !important;
}

.site-footer {
    margin-top: 2.5rem;
    padding-top: 1rem;
    border-top: 1px solid var(--border-soft);
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 0.6rem;
    font-size: 0.78rem;
    color: var(--ink-muted);
}
</style>
"""


def render_html(markup: str) -> None:
    """Render raw HTML safely without CommonMark indented-code-block glitches."""
    cleaned = "\n".join(line.lstrip() for line in markup.strip().splitlines() if line.strip())
    st.markdown(cleaned, unsafe_allow_html=True)


def inject_styles() -> None:
    render_html(CUSTOM_CSS)
