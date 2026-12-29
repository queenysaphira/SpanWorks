"""
Menu 1: Vector Operations and Visualization.
Covers all 8 required operations across R2 and R3 (locking Cross Product to R3),
with color-coded vector controls, presets, interactive Plotly charts, full KaTeX
derivations, algebraic verification checks, and on-demand PDF calculation export.
"""

from __future__ import annotations

from html import escape
import streamlit as st

from src.styles import render_html
from src.vector_math import (
    OPERATIONS,
    VECTOR_PRESETS,
    compute_vector_operation,
)
from src.vector_plots import build_vector_plotly_figure
from src.pdf_export import generate_vector_pdf_report


def _init_vector_state() -> None:
    # Persistent backing values + version counter ensure 100% DOM & Python sync
    defaults = {
        "vec_op": "Vector Addition",
        "vec_dim": "2D",
        "vec_ver": 0,
        "saved_ax": 3.0,
        "saved_ay": 2.0,
        "saved_az": 1.0,
        "saved_bx": 1.0,
        "saved_by": 3.0,
        "saved_bz": 2.0,
        "saved_k": 2.0,
        "vec_preset": "Standard Example",
        "vec_pdf_cache": None,  # (signature, bytes)
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


def _apply_preset() -> None:
    preset_name = st.session_state["vec_preset"]
    preset = VECTOR_PRESETS[preset_name]
    is_3d = st.session_state.get("vec_dim", "2D") == "3D" or st.session_state.get("vec_op") == "Cross Product"
    a_vals = preset["a3"] if is_3d else preset["a2"]
    b_vals = preset["b3"] if is_3d else preset["b2"]
    vals = {
        "ax": float(a_vals[0]),
        "ay": float(a_vals[1]),
        "az": float(a_vals[2]) if len(a_vals) == 3 else 0.0,
        "bx": float(b_vals[0]),
        "by": float(b_vals[1]),
        "bz": float(b_vals[2]) if len(b_vals) == 3 else 0.0,
        "k": float(preset["k"]),
    }
    for name, val in vals.items():
        st.session_state[f"saved_{name}"] = val
    st.session_state["vec_ver"] = int(st.session_state.get("vec_ver", 0)) + 1


def _swap_vectors() -> None:
    for axis in ("x", "y", "z"):
        sa, sb = f"saved_a{axis}", f"saved_b{axis}"
        st.session_state[sa], st.session_state[sb] = st.session_state[sb], st.session_state[sa]
    st.session_state["vec_ver"] = int(st.session_state.get("vec_ver", 0)) + 1


def _reset_vectors() -> None:
    st.session_state["vec_preset"] = "Standard Example"
    defaults = {"ax": 3.0, "ay": 2.0, "az": 1.0, "bx": 1.0, "by": 3.0, "bz": 2.0, "k": 2.0}
    for name, val in defaults.items():
        st.session_state[f"saved_{name}"] = val
    st.session_state["vec_ver"] = int(st.session_state.get("vec_ver", 0)) + 1


def _num_input_synced(col, label: str, field: str) -> float:
    """Render a number_input guaranteed to sync cleanly across 2D/3D switches and action buttons."""
    ver = int(st.session_state.get("vec_ver", 0))
    wkey = f"vec_v{ver}_{field}"
    skey = f"saved_{field}"
    kwargs = {} if wkey in st.session_state else {"value": float(st.session_state[skey])}
    val = float(col.number_input(label, step=0.5, format="%.2f", key=wkey, **kwargs))
    st.session_state[skey] = val
    return val


def render_vectors_page() -> None:
    """Render Menu 1: Vector Operations and Visualization."""
    _init_vector_state()

    render_html(
        """
        <div class="page-header-strip">
            <div>
                <div class="section-kicker">Menu 01 / Linear Algebra</div>
                <h1 class="page-title">Vector Operations and Visualization</h1>
                <p class="page-lead">
                    Configure vector components in R2 or R3, inspect equal-scale interactive graphs,
                    and verify every calculation step algebraically.
                </p>
            </div>
        </div>
        """
    )

    left_col, right_col = st.columns([0.36, 0.64], gap="large")

    with left_col:
        with st.container(border=True):
            st.markdown('<div class="card-label">1. Operation & Coordinate Space</div>', unsafe_allow_html=True)

            op = st.selectbox(
                "Choose vector operation",
                options=OPERATIONS,
                key="vec_op",
            )

            force_3d = op == "Cross Product"
            if force_3d:
                dim = 3
                render_html(
                    """
                    <div style="background:#F0FDFA; border:1px solid #99F6E4;
                                border-radius:8px; padding:0.55rem 0.78rem; font-size:0.82rem;
                                color:#0F766E; margin:0.35rem 0 0.7rem 0;">
                        <strong>Dimension locked to 3D (R3):</strong> Cross product is strictly defined for
                        three-dimensional vectors.
                    </div>
                    """
                )
            else:
                dim_label = st.radio(
                    "Coordinate space",
                    options=["2D", "3D"],
                    horizontal=True,
                    key="vec_dim",
                )
                dim = 3 if dim_label == "3D" else 2

            # Quick presets
            st.markdown('<div class="card-label" style="margin-top:0.85rem;">2. Demo Preset</div>', unsafe_allow_html=True)
            p_col1, p_col2 = st.columns([0.72, 0.28], gap="small")
            with p_col1:
                st.selectbox(
                    "Preset scenario",
                    options=list(VECTOR_PRESETS.keys()),
                    key="vec_preset",
                    label_visibility="collapsed",
                )
            with p_col2:
                st.button("Load", on_click=_apply_preset, width="stretch")

            st.caption(str(VECTOR_PRESETS[st.session_state["vec_preset"]]["note"]))

            # Vector A components (Teal indicator)
            st.markdown(
                '<div class="card-label" style="margin-top:0.85rem;"><span class="dot-teal"></span> Vector A Components</div>',
                unsafe_allow_html=True,
            )
            if dim == 2:
                c1, c2 = st.columns(2, gap="small")
                ax = _num_input_synced(c1, "Ax", "ax")
                ay = _num_input_synced(c2, "Ay", "ay")
                vec_a = [ax, ay]
            else:
                c1, c2, c3 = st.columns(3, gap="small")
                ax = _num_input_synced(c1, "Ax", "ax")
                ay = _num_input_synced(c2, "Ay", "ay")
                az = _num_input_synced(c3, "Az", "az")
                vec_a = [ax, ay, az]

            needs_b = op not in ("Scalar Multiplication", "Vector Magnitude")
            vec_b = None
            scalar_k = float(st.session_state["saved_k"])

            if needs_b:
                st.markdown(
                    '<div class="card-label" style="margin-top:0.8rem;"><span class="dot-cobalt"></span> Vector B Components</div>',
                    unsafe_allow_html=True,
                )
                if dim == 2:
                    b1, b2 = st.columns(2, gap="small")
                    bx = _num_input_synced(b1, "Bx", "bx")
                    by = _num_input_synced(b2, "By", "by")
                    vec_b = [bx, by]
                else:
                    b1, b2, b3 = st.columns(3, gap="small")
                    bx = _num_input_synced(b1, "Bx", "bx")
                    by = _num_input_synced(b2, "By", "by")
                    bz = _num_input_synced(b3, "Bz", "bz")
                    vec_b = [bx, by, bz]
            elif op == "Scalar Multiplication":
                st.markdown(
                    '<div class="card-label" style="margin-top:0.8rem;"><span class="dot-coral"></span> Scalar Multiplier (k)</div>',
                    unsafe_allow_html=True,
                )
                k_ver = int(st.session_state.get("vec_ver", 0))
                k_wkey = f"vec_v{k_ver}_k"
                k_kwargs = {} if k_wkey in st.session_state else {"value": float(st.session_state["saved_k"])}
                scalar_k = float(
                    st.slider(
                        "Adjust scalar k",
                        min_value=-5.0,
                        max_value=5.0,
                        step=0.25,
                        key=k_wkey,
                        **k_kwargs,
                    )
                )
                st.session_state["saved_k"] = scalar_k
            else:
                st.caption("Vector Magnitude operates on Vector A only.")

            st.markdown("<div style='height:0.6rem;'></div>", unsafe_allow_html=True)
            act1, act2 = st.columns(2, gap="small")
            if needs_b:
                act1.button("Swap A <-> B", on_click=_swap_vectors, width="stretch")
            else:
                act1.button("Swap A <-> B", disabled=True, width="stretch")
            act2.button("Reset Inputs", on_click=_reset_vectors, width="stretch")

    # Compute mathematical result
    result = compute_vector_operation(op, vec_a, vec_b=vec_b, scalar_k=scalar_k)

    with right_col:
        with st.container(border=True):
            st.markdown(
                f'<div class="card-label">Interactive {"3D" if dim == 3 else "2D"} Graph &mdash; {escape(op)}</div>',
                unsafe_allow_html=True,
            )
            fig = build_vector_plotly_figure(result)
            st.plotly_chart(
                fig,
                width="stretch",
                config={
                    "displaylogo": False,
                    "modeBarButtonsToRemove": ["lasso2d", "select2d"],
                    "toImageButtonOptions": {
                        "format": "png",
                        "filename": f"spanworks_{op.lower().replace(' ', '_')}_{dim}d",
                        "scale": 2,
                    },
                },
            )
            hint = (
                "Drag to orbit 3D view, scroll to zoom, and double-click to reset camera."
                if dim == 3
                else "Scroll to zoom, drag to pan, or click the camera icon to export a high-res PNG."
            )
            st.caption(hint)

    # Full-width Mathematical Derivation & Verification section
    if result.warning:
        st.warning(result.warning)

    with st.container(border=True):
        st.markdown(
            f'<div class="section-kicker">Mathematical Derivation</div>'
            f'<div class="card-title">{escape(op)} &mdash; Step-by-Step Solution</div>',
            unsafe_allow_html=True,
        )

        # Uniform clean metric readout row
        metric_boxes = "".join(
            f'<div class="metric-box">'
            f'<div class="metric-box-label">{escape(lbl)}</div>'
            f'<div class="metric-box-value">{escape(val)}</div>'
            f'</div>'
            for lbl, val in result.extra_metrics
        )
        render_html(f'<div class="metric-strip">{metric_boxes}</div>')

        f_col1, f_col2 = st.columns(2, gap="medium")
        with f_col1:
            with st.container(border=True, key="formula_well_vec_gen"):
                st.markdown('<div class="card-label">General Formula</div>', unsafe_allow_html=True)
                st.latex(result.formula_latex)
        with f_col2:
            with st.container(border=True, key="formula_well_vec_sub"):
                st.markdown('<div class="card-label">Numerical Substitution</div>', unsafe_allow_html=True)
                st.latex(result.substitution_latex)

        st.markdown('<div class="card-label" style="margin-top:0.55rem;">Evaluated Result</div>', unsafe_allow_html=True)
        with st.container(border=True, key="emerald_result_vec"):
            st.latex(result.result_latex)

        interp_col, check_col = st.columns([0.52, 0.48], gap="large")
        with interp_col:
            st.markdown('<div class="card-label">Geometric Interpretation</div>', unsafe_allow_html=True)
            st.markdown(
                f'<p style="font-size:0.92rem; line-height:1.62; color:#334155;">{escape(result.interpretation)}</p>',
                unsafe_allow_html=True,
            )
            with st.expander("Detailed step-by-step walkthrough", expanded=False):
                steps_html = "".join(
                    f'<div class="step-item">'
                    f'<span class="step-num">{idx:02d}</span>'
                    f'<span>{escape(step)}</span>'
                    f'</div>'
                    for idx, step in enumerate(result.step_by_step, start=1)
                )
                st.markdown(steps_html, unsafe_allow_html=True)

        with check_col:
            st.markdown('<div class="card-label">Algebraic Verification Checks</div>', unsafe_allow_html=True)
            if result.checks:
                for chk in result.checks:
                    tag_cls = "check-tag-pass" if chk.passed else "check-tag-note"
                    tag_txt = "VERIFIED" if chk.passed else "NOTE"
                    render_html(
                        f"""
                        <div class="check-row">
                            <span class="{tag_cls}">{tag_txt}</span>
                            <div>
                                <div style="font-weight:600; color:#0F172A;">{escape(chk.label)}</div>
                                <div class="mono" style="font-size:0.79rem; color:#475569;">{escape(chk.statement)}</div>
                            </div>
                        </div>
                        """
                    )
            else:
                st.caption("No algebraic verification checks apply to an undefined zero-vector input.")

        # On-demand PDF export footer
        st.markdown("<hr style='border:none; border-top:1px solid #E2E8F0; margin:1rem 0 0.85rem 0;' />", unsafe_allow_html=True)
        sig = (
            op,
            dim,
            tuple(round(float(x), 4) for x in vec_a),
            tuple(round(float(x), 4) for x in vec_b) if vec_b is not None else None,
            round(float(scalar_k), 4),
        )
        cached = st.session_state.get("vec_pdf_cache")
        exp_c1, exp_c2 = st.columns([0.65, 0.35], vertical_alignment="center")
        with exp_c1:
            st.caption("Export an A4 PDF calculation sheet containing inputs, derivations, verification checks, and the plotted figure.")
        with exp_c2:
            if cached is not None and cached[0] == sig:
                st.download_button(
                    "Download Calculation Sheet (PDF)",
                    data=cached[1],
                    file_name=f"SpanWorks_{op.lower().replace(' ', '_')}_{dim}D.pdf",
                    mime="application/pdf",
                    width="stretch",
                )
            else:
                if st.button("Generate PDF Sheet", width="stretch"):
                    with st.spinner("Rendering calculation sheet and figure..."):
                        pdf_bytes = generate_vector_pdf_report(result)
                        st.session_state["vec_pdf_cache"] = (sig, pdf_bytes)
                    st.rerun()
