"""
Menu 2: Geometric Transformations.
Supports all 5 required matrix-based transformations (Rotation, Scaling, Reflection,
Shearing, Translation) in Single Transformation mode, plus a Composite Pipeline mode
for chaining multiple 3x3 homogeneous matrices and demonstrating non-commutativity.
"""

from __future__ import annotations

from io import BytesIO
from html import escape
from typing import Dict, List
import pandas as pd
from PIL import Image, ImageOps
import streamlit as st

from src.styles import render_html
from src.transform_engine import (
    REFLECTION_AXES,
    SAMPLE_IMAGES,
    TRANSFORMATIONS,
    TransformationSpec,
    build_transformation,
    compose_transformations,
    generate_sample_image,
    matrix_to_latex,
    resize_if_large,
    warp_image_homogeneous,
)
from src.transform_plots import build_coordinate_plane_figure


@st.cache_data(show_spinner=False)
def _get_sample_image_cached(name: str) -> Image.Image:
    return generate_sample_image(name)


def _image_to_png_bytes(img: Image.Image) -> bytes:
    buf = BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def _init_transform_state() -> None:
    defaults = {
        "tr_ver": 0,
        "saved_tr_mode": "Single Transformation",
        "saved_tr_sample": SAMPLE_IMAGES[0],
        "saved_tr_kind": "Rotation",
        "saved_tr_rot_deg": 30,
        "saved_tr_sx": 1.40,
        "saved_tr_sy": 1.00,
        "saved_tr_lock_scale": False,
        "saved_tr_ref_axis": REFLECTION_AXES[0],
        "saved_tr_shx": 0.45,
        "saved_tr_shy": 0.00,
        "saved_tr_tx": 70,
        "saved_tr_ty": 45,
        "saved_tr_show_basis": True,
        "tr_chain_ver": 0,
        "tr_chain": [
            {"kind": "Rotation", "params": {"angle_deg": 30}},
            {"kind": "Shearing", "params": {"shx": 0.35, "shy": 0.0}},
        ],
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


def _reset_single_params() -> None:
    resets = {
        "rot_deg": 30,
        "sx": 1.40,
        "sy": 1.00,
        "lock_scale": False,
        "ref_axis": REFLECTION_AXES[0],
        "shx": 0.45,
        "shy": 0.00,
        "tx": 70,
        "ty": 45,
    }
    for name, val in resets.items():
        st.session_state[f"saved_tr_{name}"] = val
    st.session_state["tr_ver"] = int(st.session_state.get("tr_ver", 0)) + 1


def _set_rot_angle(deg: int) -> None:
    st.session_state["saved_tr_rot_deg"] = deg
    st.session_state["tr_ver"] = int(st.session_state.get("tr_ver", 0)) + 1


def _slider_synced(label: str, min_val, max_val, step, field: str):
    """Render a slider synced cleanly across transformation switches and quick-action buttons."""
    ver = int(st.session_state.get("tr_ver", 0))
    wkey = f"tr_v{ver}_{field}"
    skey = f"saved_tr_{field}"
    kwargs = {} if wkey in st.session_state else {"value": st.session_state[skey]}
    val = st.slider(label, min_val, max_val, step=step, key=wkey, **kwargs)
    st.session_state[skey] = val
    return val


def _checkbox_synced(label: str, field: str) -> bool:
    ver = int(st.session_state.get("tr_ver", 0))
    wkey = f"tr_v{ver}_{field}"
    skey = f"saved_tr_{field}"
    kwargs = {} if wkey in st.session_state else {"value": bool(st.session_state[skey])}
    val = bool(st.checkbox(label, key=wkey, **kwargs))
    st.session_state[skey] = val
    return val


def _radio_synced(label: str, options: List[str], field: str, horizontal: bool = False) -> str:
    ver = int(st.session_state.get("tr_ver", 0))
    wkey = f"tr_v{ver}_{field}"
    skey = f"saved_tr_{field}"
    kwargs = {} if wkey in st.session_state else {"index": options.index(str(st.session_state[skey]))}
    val = str(st.radio(label, options=options, horizontal=horizontal, key=wkey, **kwargs))
    st.session_state[skey] = val
    return val


def _selectbox_synced(label: str, options: List[str], field: str) -> str:
    ver = int(st.session_state.get("tr_ver", 0))
    wkey = f"tr_v{ver}_{field}"
    skey = f"saved_tr_{field}"
    kwargs = {} if wkey in st.session_state else {"index": options.index(str(st.session_state[skey]))}
    val = str(st.selectbox(label, options=options, key=wkey, **kwargs))
    st.session_state[skey] = val
    return val


def _reverse_chain_order() -> None:
    st.session_state["tr_chain"] = list(reversed(st.session_state["tr_chain"]))
    st.session_state["tr_chain_ver"] += 1


def _reset_chain() -> None:
    st.session_state["tr_chain"] = [
        {"kind": "Rotation", "params": {"angle_deg": 30}},
        {"kind": "Shearing", "params": {"shx": 0.35, "shy": 0.0}},
    ]
    st.session_state["tr_chain_ver"] += 1


def _default_params_for(kind: str) -> Dict[str, object]:
    if kind == "Rotation":
        return {"angle_deg": 30}
    if kind == "Scaling":
        return {"sx": 1.25, "sy": 0.9}
    if kind == "Reflection":
        return {"axis": REFLECTION_AXES[0]}
    if kind == "Shearing":
        return {"shx": 0.35, "shy": 0.0}
    return {"tx": 60, "ty": 40}


def render_transforms_page() -> None:
    """Render Menu 2: Geometric Transformations."""
    _init_transform_state()

    render_html(
        """
        <div class="page-header-strip">
            <div>
                <div class="section-kicker">Menu 02 / Matrix Geometry</div>
                <h1 class="page-title">Geometric Transformations</h1>
                <p class="page-lead">
                    Apply 2x2 linear matrices and 3x3 homogeneous matrices to any uploaded or built-in image.
                    Switch to Composite Pipeline mode to stack transformations and observe non-commutativity.
                </p>
            </div>
        </div>
        """
    )

    # Top Control Strip: Image Input | Mode | Parameters
    with st.container(border=True):
        top_c1, top_c2, top_c3 = st.columns([0.33, 0.33, 0.34], gap="large")

        with top_c1:
            st.markdown('<div class="card-label">1. Image Input</div>', unsafe_allow_html=True)
            uploaded = st.file_uploader(
                "Upload PNG, JPG, JPEG, or WEBP",
                type=["png", "jpg", "jpeg", "webp"],
                label_visibility="collapsed",
            )
            if uploaded is None:
                sample_name = _selectbox_synced("Built-in demonstration plate", SAMPLE_IMAGES, "sample")
                source_img = _get_sample_image_cached(sample_name)
                source_label = f"Sample: {sample_name}"
            else:
                raw_img = ImageOps.exif_transpose(Image.open(uploaded))
                source_img = resize_if_large(raw_img, max_edge=760)
                source_label = f"Uploaded: {uploaded.name}"

        with top_c2:
            st.markdown('<div class="card-label">2. Transformation Mode</div>', unsafe_allow_html=True)
            mode = _radio_synced(
                "Select working mode",
                ["Single Transformation", "Composite Pipeline (Chained)"],
                "mode",
                horizontal=False,
            )
            if mode == "Single Transformation":
                kind = _selectbox_synced("Choose transformation", TRANSFORMATIONS, "kind")
            else:
                kind = "Composite"
                st.caption("Combine up to 4 transformations sequentially: M_total = M_k ... M_2 M_1.")

        with top_c3:
            st.markdown('<div class="card-label">3. Parameters</div>', unsafe_allow_html=True)

            if mode == "Single Transformation":
                params: Dict[str, object] = {}
                if kind == "Rotation":
                    deg = _slider_synced("Rotation angle (degrees CCW)", -360, 360, 5, "rot_deg")
                    qb = st.columns(5, gap="small")
                    for col_btn, val in zip(qb, (-90, 30, 45, 90, 180)):
                        col_btn.button(f"{val}", key=f"rot_q_{val}", on_click=_set_rot_angle, args=(val,), width="stretch")
                    params = {"angle_deg": deg}

                elif kind == "Scaling":
                    lock = _checkbox_synced("Uniform scaling (Sx = Sy)", "lock_scale")
                    sx = _slider_synced("Horizontal scale (Sx)", 0.25, 2.50, 0.05, "sx")
                    if lock:
                        sy = sx
                        st.caption(f"Vertical scale (Sy) locked to {sy:.2f}")
                    else:
                        sy = _slider_synced("Vertical scale (Sy)", 0.25, 2.50, 0.05, "sy")
                    params = {"sx": sx, "sy": sy}

                elif kind == "Reflection":
                    axis = _radio_synced("Reflection axis / line", REFLECTION_AXES, "ref_axis")
                    params = {"axis": axis}

                elif kind == "Shearing":
                    shx = _slider_synced("Horizontal shear (Shx)", -1.25, 1.25, 0.05, "shx")
                    shy = _slider_synced("Vertical shear (Shy)", -1.25, 1.25, 0.05, "shy")
                    params = {"shx": shx, "shy": shy}

                else:  # Translation
                    tx = _slider_synced("Horizontal shift Tx (px, + right)", -220, 220, 5, "tx")
                    ty = _slider_synced("Vertical shift Ty (px, + up)", -220, 220, 5, "ty")
                    params = {"tx": tx, "ty": ty}

                st.button("Reset Parameters", on_click=_reset_single_params, width="stretch")
            else:
                st.caption("Edit, reorder, or add steps in the matrix chain builder below.")
                cb1, cb2 = st.columns(2, gap="small")
                cb1.button("Reverse Order", on_click=_reverse_chain_order, width="stretch")
                cb2.button("Reset Chain", on_click=_reset_chain, width="stretch")

    # Build transformation matrix (Single vs Composite)
    single_spec: TransformationSpec | None = None
    chain_specs: List[TransformationSpec] = []

    if mode == "Single Transformation":
        single_spec = build_transformation(kind, params)
        active_matrix = single_spec.matrix_3x3
        has_translation = kind == "Translation"
    else:
        with st.container(border=True):
            st.markdown(
                '<div class="card-label">Composite Matrix Pipeline Builder (Step 1 applied first -> Step N last)</div>',
                unsafe_allow_html=True,
            )
            chain: List[Dict[str, object]] = st.session_state["tr_chain"]
            ver = int(st.session_state["tr_chain_ver"])
            updated_chain: List[Dict[str, object]] = []
            remove_idx = None

            for idx, item in enumerate(chain):
                sc1, sc2, sc3 = st.columns([0.24, 0.66, 0.10], vertical_alignment="center")
                with sc1:
                    step_kind = st.selectbox(
                        f"Step {idx + 1}",
                        options=TRANSFORMATIONS,
                        index=TRANSFORMATIONS.index(str(item["kind"])),
                        key=f"chain_v{ver}_kind_{idx}",
                    )
                cur_params = dict(item["params"]) if step_kind == item["kind"] else _default_params_for(step_kind)

                with sc2:
                    if step_kind == "Rotation":
                        val = st.slider(
                            f"Step {idx + 1} Angle (deg)",
                            -180,
                            180,
                            int(cur_params.get("angle_deg", 30)),
                            step=5,
                            key=f"chain_v{ver}_rot_{idx}",
                        )
                        cur_params = {"angle_deg": val}
                    elif step_kind == "Scaling":
                        p1, p2 = st.columns(2)
                        vx = p1.slider(
                            f"Step {idx + 1} Sx",
                            0.3,
                            2.2,
                            float(cur_params.get("sx", 1.25)),
                            step=0.05,
                            key=f"chain_v{ver}_sx_{idx}",
                        )
                        vy = p2.slider(
                            f"Step {idx + 1} Sy",
                            0.3,
                            2.2,
                            float(cur_params.get("sy", 0.9)),
                            step=0.05,
                            key=f"chain_v{ver}_sy_{idx}",
                        )
                        cur_params = {"sx": vx, "sy": vy}
                    elif step_kind == "Reflection":
                        ax_val = st.selectbox(
                            f"Step {idx + 1} Axis",
                            options=REFLECTION_AXES,
                            index=REFLECTION_AXES.index(str(cur_params.get("axis", REFLECTION_AXES[0]))),
                            key=f"chain_v{ver}_ref_{idx}",
                        )
                        cur_params = {"axis": ax_val}
                    elif step_kind == "Shearing":
                        p1, p2 = st.columns(2)
                        vx = p1.slider(
                            f"Step {idx + 1} Shx",
                            -1.0,
                            1.0,
                            float(cur_params.get("shx", 0.35)),
                            step=0.05,
                            key=f"chain_v{ver}_shx_{idx}",
                        )
                        vy = p2.slider(
                            f"Step {idx + 1} Shy",
                            -1.0,
                            1.0,
                            float(cur_params.get("shy", 0.0)),
                            step=0.05,
                            key=f"chain_v{ver}_shy_{idx}",
                        )
                        cur_params = {"shx": vx, "shy": vy}
                    else:
                        p1, p2 = st.columns(2)
                        vx = p1.slider(
                            f"Step {idx + 1} Tx (px)",
                            -180,
                            180,
                            int(cur_params.get("tx", 60)),
                            step=5,
                            key=f"chain_v{ver}_tx_{idx}",
                        )
                        vy = p2.slider(
                            f"Step {idx + 1} Ty (px)",
                            -180,
                            180,
                            int(cur_params.get("ty", 40)),
                            step=5,
                            key=f"chain_v{ver}_ty_{idx}",
                        )
                        cur_params = {"tx": vx, "ty": vy}

                with sc3:
                    if len(chain) > 1 and st.button("Remove", key=f"chain_v{ver}_rm_{idx}", width="stretch"):
                        remove_idx = idx

                updated_chain.append({"kind": step_kind, "params": cur_params})

            if remove_idx is not None:
                updated_chain.pop(remove_idx)
                st.session_state["tr_chain"] = updated_chain
                st.session_state["tr_chain_ver"] += 1
                st.rerun()

            st.session_state["tr_chain"] = updated_chain

            if len(updated_chain) < 4:
                add_c1, add_c2 = st.columns([0.35, 0.65], vertical_alignment="center")
                with add_c1:
                    if st.button("+ Add Transformation Step", width="stretch"):
                        next_kind = TRANSFORMATIONS[len(updated_chain) % len(TRANSFORMATIONS)]
                        st.session_state["tr_chain"].append(
                            {"kind": next_kind, "params": _default_params_for(next_kind)}
                        )
                        st.session_state["tr_chain_ver"] += 1
                        st.rerun()
                with add_c2:
                    st.caption(
                        "Click 'Reverse Order' above to demonstrate visually that matrix multiplication is non-commutative (M2 * M1 != M1 * M2)."
                    )

        chain_specs = [build_transformation(str(item["kind"]), dict(item["params"])) for item in updated_chain]
        active_matrix, composite_eq_latex = compose_transformations(chain_specs)
        has_translation = abs(active_matrix[0, 2]) > 1e-6 or abs(active_matrix[1, 2]) > 1e-6

    # Apply vectorized inverse-bilinear warp
    warp = warp_image_homogeneous(
        source_img,
        active_matrix,
        include_origin_frame=has_translation,
        show_origin_outline=has_translation,
    )

    # Side-by-side Image Comparison Stage
    with st.container(border=True):
        hdr1, hdr2 = st.columns([0.74, 0.26], vertical_alignment="center")
        with hdr1:
            st.markdown(
                '<div class="section-kicker">Visual Comparison</div>'
                '<div class="card-title">Original Image vs. Transformed Output</div>',
                unsafe_allow_html=True,
            )
        with hdr2:
            png_bytes = _image_to_png_bytes(warp.transformed_image)
            dl_name = (
                f"SpanWorks_{kind.lower()}.png"
                if mode == "Single Transformation"
                else "SpanWorks_composite_pipeline.png"
            )
            st.download_button(
                "Download Result (PNG)",
                data=png_bytes,
                file_name=dl_name,
                mime="image/png",
                width="stretch",
            )

        img_c1, img_c2 = st.columns(2, gap="large")
        with img_c1:
            st.markdown(
                f'<div class="card-label">Original &mdash; {source_img.width} x {source_img.height} px ({escape(source_label)})</div>',
                unsafe_allow_html=True,
            )
            with st.container(border=True, key="image_mat_orig"):
                st.image(source_img, width="stretch")
        with img_c2:
            trans_note = " (dashed teal box = original frame)" if has_translation else " (auto-expanded canvas)"
            st.markdown(
                f'<div class="card-label">Transformed &mdash; {warp.transformed_image.width} x {warp.transformed_image.height} px{trans_note}</div>',
                unsafe_allow_html=True,
            )
            with st.container(border=True, key="image_mat_trans"):
                st.image(warp.transformed_image, width="stretch")

    # Parameters + Matrix Display Row
    mat_c1, mat_c2 = st.columns([0.42, 0.58], gap="large")

    with mat_c1:
        with st.container(border=True):
            st.markdown('<div class="card-label">Parameters & Geometric Properties</div>', unsafe_allow_html=True)

            if single_spec is not None:
                df_params = pd.DataFrame(single_spec.summary_rows, columns=["Property", "Value"])
                st.dataframe(df_params, width="stretch", hide_index=True)
                st.markdown(
                    f'<p style="font-size:0.89rem; line-height:1.58; color:#475569; margin-top:0.7rem;">{escape(single_spec.explanation)}</p>',
                    unsafe_allow_html=True,
                )
            else:
                pipe_rows = []
                for idx, sp in enumerate(chain_specs, start=1):
                    detail = ", ".join(f"{k}={v}" for k, v in sp.params.items())
                    pipe_rows.append((f"Step {idx} (M{idx})", sp.kind, detail))
                df_pipe = pd.DataFrame(pipe_rows, columns=["Order", "Operation", "Parameters"])
                st.dataframe(df_pipe, width="stretch", hide_index=True)
                st.caption(
                    "Each step's 3x3 matrix left-multiplies the previous state so Step 1 acts on the coordinates first."
                )

            if abs(warp.determinant) < 1e-8:
                orient_str = "Singular (0)"
            elif warp.orientation_preserved:
                orient_str = "Preserved (+)"
            else:
                orient_str = "Reversed (-)"

            render_html(
                f"""
                <div class="metric-strip-3">
                    <div class="metric-box">
                        <div class="metric-box-label">det(M)</div>
                        <div class="metric-box-value">{warp.determinant:.4f}</div>
                    </div>
                    <div class="metric-box">
                        <div class="metric-box-label">Area Scale</div>
                        <div class="metric-box-value">{warp.area_factor:.4f}x</div>
                    </div>
                    <div class="metric-box">
                        <div class="metric-box-label">Orientation</div>
                        <div class="metric-box-value">{orient_str}</div>
                    </div>
                </div>
                """
            )

    with mat_c2:
        with st.container(border=True):
            st.markdown('<div class="card-label">Corresponding Transformation Matrix</div>', unsafe_allow_html=True)

            if single_spec is not None:
                if single_spec.symbolic_2x2_latex:
                    with st.container(border=True, key="formula_well_tr_2x2"):
                        st.caption("Symbolic 2x2 linear matrix:")
                        st.latex(single_spec.symbolic_2x2_latex)
                with st.container(border=True, key="emerald_result_tr_3x3"):
                    st.caption("3x3 Homogeneous matrix and coordinate equation:")
                    st.latex(single_spec.symbolic_3x3_latex)
                    st.latex(single_spec.equation_latex)
            else:
                with st.container(border=True, key="emerald_result_tr_comp"):
                    st.caption("Combined 3x3 homogeneous transformation matrix:")
                    st.latex(composite_eq_latex)
                with st.container(border=True, key="formula_well_tr_steps"):
                    st.caption("Individual step matrices:")
                    for idx, sp in enumerate(chain_specs, start=1):
                        st.latex(rf"M_{{{idx}}}\text{{ ({sp.kind})}} = " + matrix_to_latex(sp.matrix_3x3, 4))

            with st.expander("Why 3x3 homogeneous coordinates?", expanded=False):
                st.markdown(
                    "Linear transformations in R2 (rotation, scaling, reflection, and shearing) are represented by 2x2 matrices "
                    "and always fix the origin (0, 0). Translation adds a constant offset (Tx, Ty), which cannot be expressed as a 2x2 "
                    "matrix product. Embedding points as [x, y, 1]^T inside 3x3 homogeneous coordinates unifies every geometric "
                    "transformation under a single matrix multiplication operation."
                )

    # Bottom Row: Corner Coordinate Table + Plotly Coordinate-Plane View
    bot_c1, bot_c2 = st.columns([0.38, 0.62], gap="large")

    with bot_c1:
        with st.container(border=True):
            st.markdown('<div class="card-label">Corner Coordinate Mapping</div>', unsafe_allow_html=True)
            labels = ["Top-Left (TL)", "Top-Right (TR)", "Bottom-Right (BR)", "Bottom-Left (BL)"]
            rows_tbl = []
            for lbl, o_pt, t_pt in zip(labels, warp.original_corners, warp.transformed_corners):
                rows_tbl.append(
                    {
                        "Corner": lbl,
                        "Original (x, y)": f"({o_pt[0]:.1f}, {o_pt[1]:.1f})",
                        "Transformed (x', y')": f"({t_pt[0]:.1f}, {t_pt[1]:.1f})",
                    }
                )
            st.dataframe(pd.DataFrame(rows_tbl), width="stretch", hide_index=True)

            show_basis = _checkbox_synced("Overlay transformed basis vectors (e1', e2')", "show_basis")
            st.caption(
                "Coordinates are measured in pixels from the image center (+x right, +y up). "
                "Columns of the 2x2 linear block directly specify where unit basis vectors e1 and e2 land."
            )

    with bot_c2:
        with st.container(border=True):
            st.markdown('<div class="card-label">Interactive Coordinate-Plane View</div>', unsafe_allow_html=True)
            plane_fig = build_coordinate_plane_figure(
                warp,
                active_matrix,
                show_basis=show_basis,
            )
            st.plotly_chart(
                plane_fig,
                width="stretch",
                config={"displaylogo": False},
            )
