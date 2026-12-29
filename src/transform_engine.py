"""
Matrix-based 2D geometric transformation engine using 3x3 homogeneous coordinates
and vectorized inverse bilinear image warping (pure NumPy + Pillow).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple
import math
import numpy as np
from PIL import Image, ImageDraw


TRANSFORMATIONS: List[str] = [
    "Rotation",
    "Scaling",
    "Reflection",
    "Shearing",
    "Translation",
]

REFLECTION_AXES: List[str] = [
    "Across the X-axis (y -> -y)",
    "Across the Y-axis (x -> -x)",
    "Across the Origin (x, y -> -x, -y)",
    "Across the line y = x",
    "Across the line y = -x",
]


@dataclass
class TransformationSpec:
    kind: str
    params: Dict[str, object]
    matrix_3x3: np.ndarray
    symbolic_2x2_latex: Optional[str]
    symbolic_3x3_latex: str
    numeric_3x3_latex: str
    equation_latex: str
    summary_rows: List[Tuple[str, str]]
    explanation: str


@dataclass
class WarpOutput:
    transformed_image: Image.Image
    original_corners: np.ndarray       # shape (4, 2) in centered Cartesian coords
    transformed_corners: np.ndarray    # shape (4, 2) in centered Cartesian coords
    canvas_bounds: Tuple[float, float, float, float]  # xmin, xmax, ymin, ymax
    determinant: float
    area_factor: float
    orientation_preserved: bool


def _f(val: float, decimals: int = 4) -> str:
    if abs(val) < 1e-10:
        val = 0.0
    r = round(float(val), decimals)
    if abs(r - round(r)) < 1e-9:
        return str(int(round(r)))
    return f"{r:.{decimals}f}".rstrip("0").rstrip(".")


def matrix_to_latex(m: np.ndarray, decimals: int = 4) -> str:
    rows = []
    for row in m:
        rows.append(" & ".join(_f(x, decimals) for x in row))
    return r"\begin{bmatrix} " + r" \\ ".join(rows) + r" \end{bmatrix}"


def build_transformation(kind: str, params: Dict[str, object]) -> TransformationSpec:
    """Construct exact 3x3 homogeneous matrix and LaTeX notation for a single transformation."""
    if kind == "Rotation":
        deg = float(params.get("angle_deg", 30.0))
        rad = math.radians(deg)
        c, s = math.cos(rad), math.sin(rad)
        m = np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]], dtype=float)
        sym2 = r"R(\theta) = \begin{bmatrix} \cos\theta & -\sin\theta \\ \sin\theta & \cos\theta \end{bmatrix}"
        sym3 = (
            r"\begin{bmatrix} "
            r"\cos\theta & -\sin\theta & 0 \\ "
            r"\sin\theta & \cos\theta & 0 \\ "
            r"0 & 0 & 1 \end{bmatrix}"
        )
        rows = [
            ("Transformation", "Rotation (Counter-Clockwise)"),
            ("Angle (theta)", f"{_f(deg, 2)} deg ({_f(rad, 4)} rad)"),
            ("cos(theta), sin(theta)", f"{_f(c, 4)}, {_f(s, 4)}"),
            ("Pivot Point", "Image center (0, 0)"),
        ]
        expl = (
            f"Rotates every coordinate counter-clockwise by {_f(deg, 2)} deg about the image center. "
            "Rotation is a rigid orthogonal transformation: det(M) = 1, preserving both lengths and angles."
        )

    elif kind == "Scaling":
        sx = float(params.get("sx", 1.4))
        sy = float(params.get("sy", 1.0))
        m = np.array([[sx, 0.0, 0.0], [0.0, sy, 0.0], [0.0, 0.0, 1.0]], dtype=float)
        sym2 = r"S(s_x, s_y) = \begin{bmatrix} s_x & 0 \\ 0 & s_y \end{bmatrix}"
        sym3 = (
            r"M_S(s_x, s_y) = \begin{bmatrix} "
            r"s_x & 0 & 0 \\ 0 & s_y & 0 \\ 0 & 0 & 1 \end{bmatrix}"
        )
        rows = [
            ("Transformation", "Scaling"),
            ("Horizontal Scale (Sx)", _f(sx, 2)),
            ("Vertical Scale (Sy)", _f(sy, 2)),
            ("Area Scale |Sx * Sy|", f"{_f(abs(sx * sy), 3)}x"),
        ]
        expl = (
            f"Scales x-coordinates by {_f(sx, 2)} and y-coordinates by {_f(sy, 2)} relative to the center. "
            f"Total surface area changes by |det(M)| = {_f(abs(sx * sy), 3)}x."
        )

    elif kind == "Reflection":
        axis = str(params.get("axis", REFLECTION_AXES[0]))
        if axis == REFLECTION_AXES[0]:
            m2 = np.array([[1.0, 0.0], [0.0, -1.0]])
            rule = "(x, y) -> (x, -y)"
            sym2 = r"F_x = \begin{bmatrix} 1 & 0 \\ 0 & -1 \end{bmatrix}"
        elif axis == REFLECTION_AXES[1]:
            m2 = np.array([[-1.0, 0.0], [0.0, 1.0]])
            rule = "(x, y) -> (-x, y)"
            sym2 = r"F_y = \begin{bmatrix} -1 & 0 \\ 0 & 1 \end{bmatrix}"
        elif axis == REFLECTION_AXES[2]:
            m2 = np.array([[-1.0, 0.0], [0.0, -1.0]])
            rule = "(x, y) -> (-x, -y)"
            sym2 = r"F_O = \begin{bmatrix} -1 & 0 \\ 0 & -1 \end{bmatrix}"
        elif axis == REFLECTION_AXES[3]:
            m2 = np.array([[0.0, 1.0], [1.0, 0.0]])
            rule = "(x, y) -> (y, x)"
            sym2 = r"F_{y=x} = \begin{bmatrix} 0 & 1 \\ 1 & 0 \end{bmatrix}"
        else:
            m2 = np.array([[0.0, -1.0], [-1.0, 0.0]])
            rule = "(x, y) -> (-y, -x)"
            sym2 = r"F_{y=-x} = \begin{bmatrix} 0 & -1 \\ -1 & 0 \end{bmatrix}"

        m = np.eye(3, dtype=float)
        m[:2, :2] = m2
        sym3 = r"M_{\text{ref}} = " + matrix_to_latex(m, 0)
        det_val = float(np.linalg.det(m2))
        rows = [
            ("Transformation", "Reflection"),
            ("Reflection Axis", axis),
            ("Coordinate Mapping", rule),
            ("Orientation", "Preserved (180 deg rotation)" if det_val > 0 else "Reversed (mirror flip, det = -1)"),
        ]
        expl = (
            f"Reflects the image {axis.lower()} via {rule}. "
            + (
                "A line reflection has determinant -1, reversing handedness while keeping all distances intact."
                if det_val < 0
                else "Reflecting across the origin has determinant +1 and is mathematically equivalent to a 180 deg rotation."
            )
        )

    elif kind == "Shearing":
        shx = float(params.get("shx", 0.45))
        shy = float(params.get("shy", 0.0))
        mx = np.array([[1.0, shx, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]], dtype=float)
        my = np.array([[1.0, 0.0, 0.0], [shy, 1.0, 0.0], [0.0, 0.0, 1.0]], dtype=float)
        m = my @ mx  # Horizontal shear first, then vertical shear
        sym2 = (
            r"H = H_y H_x = \begin{bmatrix} 1 & 0 \\ sh_y & 1 \end{bmatrix}"
            r"\begin{bmatrix} 1 & sh_x \\ 0 & 1 \end{bmatrix} = "
            r"\begin{bmatrix} 1 & sh_x \\ sh_y & 1 + sh_x sh_y \end{bmatrix}"
        )
        sym3 = (
            r"M_{\text{shear}} = \begin{bmatrix} "
            r"1 & sh_x & 0 \\ sh_y & 1 + sh_x sh_y & 0 \\ 0 & 0 & 1 \end{bmatrix}"
        )
        rows = [
            ("Transformation", "Shearing (Horizontal then Vertical)"),
            ("Horizontal Shear (Shx)", _f(shx, 2)),
            ("Vertical Shear (Shy)", _f(shy, 2)),
            ("Composition Order", "M = H_y * H_x (det = 1, area preserved)"),
        ]
        expl = (
            "Slants the image horizontally proportional to y, then vertically proportional to the shifted x. "
            "Because det(H_y H_x) = 1, shearing distorts angles while keeping total enclosed area strictly constant."
        )

    elif kind == "Translation":
        tx = float(params.get("tx", 70.0))
        ty = float(params.get("ty", 45.0))
        m = np.array([[1.0, 0.0, tx], [0.0, 1.0, ty], [0.0, 0.0, 1.0]], dtype=float)
        sym2 = None
        sym3 = (
            r"M_T(t_x, t_y) = \begin{bmatrix} "
            r"1 & 0 & t_x \\ 0 & 1 & t_y \\ 0 & 0 & 1 \end{bmatrix}"
        )
        rows = [
            ("Transformation", "Translation (Affine Shift)"),
            ("Horizontal Shift (Tx)", f"{_f(tx, 1)} px (+ right)"),
            ("Vertical Shift (Ty)", f"{_f(ty, 1)} px (+ up)"),
            ("Matrix Requirement", "3x3 Homogeneous Matrix (cannot be represented as 2x2)"),
        ]
        expl = (
            f"Shifts every pixel by ({_f(tx, 1)}, {_f(ty, 1)}) pixels in Cartesian coordinates without rotating or resizing. "
            "Because translation is affine rather than strictly linear in R2, homogeneous 3x3 coordinates are required."
        )
    else:
        raise ValueError(f"Unsupported transformation: {kind}")

    num3 = r"M = " + matrix_to_latex(m, 4)
    eq = (
        r"\begin{bmatrix} x' \\ y' \\ 1 \end{bmatrix} = "
        + matrix_to_latex(m, 4)
        + r"\begin{bmatrix} x \\ y \\ 1 \end{bmatrix}"
    )

    return TransformationSpec(
        kind=kind,
        params=dict(params),
        matrix_3x3=m,
        symbolic_2x2_latex=sym2,
        symbolic_3x3_latex=sym3,
        numeric_3x3_latex=num3,
        equation_latex=eq,
        summary_rows=rows,
        explanation=expl,
    )


def compose_transformations(specs: List[TransformationSpec]) -> Tuple[np.ndarray, str]:
    """
    Multiply a sequence of transformations in application order:
    step 1 applied first, step k applied last -> M_total = M_k @ ... @ M_2 @ M_1.
    """
    m_total = np.eye(3, dtype=float)
    for spec in specs:
        m_total = spec.matrix_3x3 @ m_total

    if not specs:
        return m_total, r"M_{\text{total}} = I_3"

    names = [f"M_{{{i + 1}}}" for i in range(len(specs))]
    product_order = r" \cdot ".join(reversed(names))
    eq_latex = (
        rf"M_{{\text{{total}}}} = {product_order} = "
        + matrix_to_latex(m_total, 4)
    )
    return m_total, eq_latex


def warp_image_homogeneous(
    image: Image.Image,
    matrix_3x3: np.ndarray,
    include_origin_frame: bool = False,
    show_origin_outline: bool = False,
    bg_rgb: Tuple[int, int, int] = (241, 245, 249),
    max_canvas_dim: int = 1300,
) -> WarpOutput:
    """
    Apply a 3x3 homogeneous transformation matrix in centered Cartesian coordinates
    using vectorized inverse bilinear mapping so no rotated/sheared corners are cropped.
    """
    rgba = image.convert("RGBA")
    arr = np.asarray(rgba, dtype=np.float32)
    h, w = arr.shape[:2]

    cx = (w - 1) / 2.0
    cy = (h - 1) / 2.0

    # Corners in centered Cartesian coordinates (+x right, +y up): TL, TR, BR, BL
    orig_corners = np.array(
        [
            [-w / 2.0, h / 2.0],
            [w / 2.0, h / 2.0],
            [w / 2.0, -h / 2.0],
            [-w / 2.0, -h / 2.0],
        ],
        dtype=float,
    )
    corners_h = np.hstack([orig_corners, np.ones((4, 1), dtype=float)])
    trans_h = (matrix_3x3 @ corners_h.T).T
    trans_corners = trans_h[:, :2] / np.where(np.abs(trans_h[:, 2:3]) > 1e-9, trans_h[:, 2:3], 1.0)

    if include_origin_frame:
        all_pts = np.vstack([orig_corners, trans_corners])
        pad = 16.0
    else:
        all_pts = trans_corners
        pad = 4.0

    xmin = float(np.min(all_pts[:, 0])) - pad
    xmax = float(np.max(all_pts[:, 0])) + pad
    ymin = float(np.min(all_pts[:, 1])) - pad
    ymax = float(np.max(all_pts[:, 1])) + pad

    span_x = max(2.0, xmax - xmin)
    span_y = max(2.0, ymax - ymin)

    # Guard memory if user enters huge scaling + shearing together
    scale_guard = min(1.0, max_canvas_dim / max(span_x, span_y))
    out_w = max(2, int(round(span_x * scale_guard)))
    out_h = max(2, int(round(span_y * scale_guard)))

    det2 = float(np.linalg.det(matrix_3x3[:2, :2]))
    if abs(det2) < 1e-8:
        blank = Image.new("RGBA", (out_w, out_h), (*bg_rgb, 255))
        return WarpOutput(
            transformed_image=blank,
            original_corners=orig_corners,
            transformed_corners=trans_corners,
            canvas_bounds=(xmin, xmax, ymin, ymax),
            determinant=det2,
            area_factor=abs(det2),
            orientation_preserved=False,
        )

    m_inv = np.linalg.inv(matrix_3x3)

    xs = np.linspace(xmin + 0.5 / scale_guard, xmax - 0.5 / scale_guard, out_w, dtype=np.float32)
    ys = np.linspace(ymax - 0.5 / scale_guard, ymin + 0.5 / scale_guard, out_h, dtype=np.float32)
    grid_x, grid_y = np.meshgrid(xs, ys)

    # Inverse map output Cartesian coordinates back to source Cartesian coordinates
    src_x = m_inv[0, 0] * grid_x + m_inv[0, 1] * grid_y + m_inv[0, 2]
    src_y = m_inv[1, 0] * grid_x + m_inv[1, 1] * grid_y + m_inv[1, 2]

    # Convert Cartesian back to source image pixel coordinates (origin top-left, y down)
    u = src_x + cx
    v = cy - src_y

    u0 = np.floor(u).astype(np.int32)
    v0 = np.floor(v).astype(np.int32)
    u1 = u0 + 1
    v1 = v0 + 1

    du = (u - u0)[..., None]
    dv = (v - v0)[..., None]

    valid = (u >= 0.0) & (u <= w - 1.0) & (v >= 0.0) & (v <= h - 1.0)

    u0_c = np.clip(u0, 0, w - 1)
    u1_c = np.clip(u1, 0, w - 1)
    v0_c = np.clip(v0, 0, h - 1)
    v1_c = np.clip(v1, 0, h - 1)

    c00 = arr[v0_c, u0_c]
    c10 = arr[v0_c, u1_c]
    c01 = arr[v1_c, u0_c]
    c11 = arr[v1_c, u1_c]

    interp = (
        c00 * (1.0 - du) * (1.0 - dv)
        + c10 * du * (1.0 - dv)
        + c01 * (1.0 - du) * dv
        + c11 * du * dv
    )

    out_rgba = np.zeros((out_h, out_w, 4), dtype=np.uint8)
    out_rgba[:, :, 0] = bg_rgb[0]
    out_rgba[:, :, 1] = bg_rgb[1]
    out_rgba[:, :, 2] = bg_rgb[2]
    out_rgba[:, :, 3] = 255

    # Alpha-composite warped pixels onto clean drafting background
    src_alpha = np.where(valid, interp[:, :, 3] / 255.0, 0.0)[..., None]
    bg_arr = np.array(bg_rgb, dtype=np.float32).reshape(1, 1, 3)
    blended_rgb = interp[:, :, :3] * src_alpha + bg_arr * (1.0 - src_alpha)
    out_rgba[:, :, :3] = np.clip(np.round(blended_rgb), 0, 255).astype(np.uint8)

    result_img = Image.fromarray(out_rgba, mode="RGBA")

    # Optionally overlay subtle dashed original bounds (especially clear for Translation)
    if show_origin_outline:
        draw = ImageDraw.Draw(result_img)
        px_pts = [
            (
                (pt[0] - xmin) / span_x * (out_w - 1),
                (ymax - pt[1]) / span_y * (out_h - 1),
            )
            for pt in orig_corners
        ]
        outline_color = (13, 148, 136, 215)
        for i in range(4):
            p1 = px_pts[i]
            p2 = px_pts[(i + 1) % 4]
            _draw_dashed_line(draw, p1, p2, outline_color, dash=8, gap=6, width=2)

    return WarpOutput(
        transformed_image=result_img,
        original_corners=orig_corners,
        transformed_corners=trans_corners,
        canvas_bounds=(xmin, xmax, ymin, ymax),
        determinant=det2,
        area_factor=abs(det2),
        orientation_preserved=det2 > 0,
    )


def _draw_dashed_line(
    draw: ImageDraw.ImageDraw,
    p1: Tuple[float, float],
    p2: Tuple[float, float],
    color: Tuple[int, int, int, int],
    dash: int = 8,
    gap: int = 6,
    width: int = 2,
) -> None:
    dx = p2[0] - p1[0]
    dy = p2[1] - p1[1]
    dist = math.hypot(dx, dy)
    if dist < 1e-6:
        return
    ux, uy = dx / dist, dy / dist
    pos = 0.0
    while pos < dist:
        end = min(pos + dash, dist)
        draw.line(
            [
                (p1[0] + ux * pos, p1[1] + uy * pos),
                (p1[0] + ux * end, p1[1] + uy * end),
            ],
            fill=color,
            width=width,
        )
        pos += dash + gap


def resize_if_large(img: Image.Image, max_edge: int = 760) -> Image.Image:
    """Keep real-time interactive image warping responsive on large camera photos."""
    w, h = img.size
    if max(w, h) <= max_edge:
        return img.convert("RGBA")
    ratio = max_edge / float(max(w, h))
    new_size = (max(1, int(round(w * ratio))), max(1, int(round(h * ratio))))
    return img.convert("RGBA").resize(new_size, Image.Resampling.LANCZOS)


def generate_sample_image(preset_name: str) -> Image.Image:
    """
    Generate crisp asymmetric technical sample images so rotation, reflection,
    shearing, scaling, and translation effects are immediately unmistakable.
    """
    w, h = 560, 380
    if preset_name == "Drafting Reference Plate":
        img = Image.new("RGBA", (w, h), (255, 255, 255, 255))
        draw = ImageDraw.Draw(img)

        # Subtle architectural grid
        for x in range(0, w, 40):
            draw.line([(x, 0), (x, h)], fill=(226, 232, 240, 255), width=1)
        for y in range(0, h, 40):
            draw.line([(0, y), (w, y)], fill=(226, 232, 240, 255), width=1)

        # Outer border + center axes
        draw.rectangle([2, 2, w - 3, h - 3], outline=(15, 23, 42, 255), width=3)
        draw.line([(0, h // 2), (w, h // 2)], fill=(148, 163, 184, 255), width=2)
        draw.line([(w // 2, 0), (w // 2, h)], fill=(148, 163, 184, 255), width=2)

        # Bold asymmetric letter 'F' (classic orientation marker in Linear Algebra)
        f_color = (13, 148, 136, 255)  # Precision Teal
        draw.rectangle([90, 75, 128, 305], fill=f_color)
        draw.rectangle([90, 75, 230, 113], fill=f_color)
        draw.rectangle([90, 168, 196, 204], fill=f_color)

        # Signal Coral directional arrow (top-right quadrant)
        rust = (234, 88, 12, 255)
        draw.line([(310, 145), (455, 85)], fill=rust, width=10)
        draw.polygon([(475, 76), (434, 68), (449, 108)], fill=rust)

        # Royal Cobalt right triangle (bottom-right quadrant)
        slate = (37, 99, 235, 255)
        draw.polygon([(330, 295), (470, 295), (470, 200)], fill=slate)

        # Amber corner anchor circle (top-left quadrant)
        ochre = (217, 119, 6, 255)
        draw.ellipse([36, 24, 72, 60], fill=ochre)

        # Corner registration ticks
        draw.rectangle([w - 38, h - 38, w - 16, h - 16], outline=(15, 23, 42, 255), width=3)
        return img

    if preset_name == "Bauhaus Geometric Study":
        img = Image.new("RGBA", (w, h), (249, 246, 239, 255))
        draw = ImageDraw.Draw(img)
        draw.rectangle([3, 3, w - 4, h - 4], outline=(24, 28, 27, 255), width=4)
        # Asymmetric composition
        draw.pieslice([65, 55, 285, 275], start=270, end=90, fill=(27, 94, 75, 255))
        draw.rectangle([200, 195, 455, 255], fill=(196, 83, 45, 255))
        draw.polygon([(305, 55), (485, 165), (305, 165)], fill=(43, 91, 132, 255))
        draw.ellipse([80, 270, 155, 345], fill=(184, 134, 45, 255))
        draw.line([(55, 310), (495, 310)], fill=(24, 28, 27, 255), width=6)
        draw.rectangle([420, 265, 485, 330], outline=(24, 28, 27, 255), width=5)
        return img

    # Industrial Engineering Blueprint Component
    img = Image.new("RGBA", (w, h), (252, 251, 248, 255))
    draw = ImageDraw.Draw(img)
    for x in range(0, w, 28):
        draw.line([(x, 0), (x, h)], fill=(235, 233, 226, 255), width=1)
    for y in range(0, h, 28):
        draw.line([(0, y), (w, y)], fill=(235, 233, 226, 255), width=1)
    draw.rectangle([4, 4, w - 5, h - 5], outline=(27, 94, 75, 255), width=3)

    # Asymmetric mechanical bracket + gear wheel
    cx, cy = 220, 195
    for k in range(10):
        ang = k * (2 * math.pi / 10)
        x1 = cx + 76 * math.cos(ang - 0.14)
        y1 = cy + 76 * math.sin(ang - 0.14)
        x2 = cx + 98 * math.cos(ang - 0.08)
        y2 = cy + 98 * math.sin(ang - 0.08)
        x3 = cx + 98 * math.cos(ang + 0.08)
        y3 = cy + 98 * math.sin(ang + 0.08)
        x4 = cx + 76 * math.cos(ang + 0.14)
        y4 = cy + 76 * math.sin(ang + 0.14)
        draw.polygon([(x1, y1), (x2, y2), (x3, y3), (x4, y4)], fill=(27, 94, 75, 255))
    draw.ellipse([cx - 80, cy - 80, cx + 80, cy + 80], fill=(27, 94, 75, 255))
    draw.ellipse([cx - 34, cy - 34, cx + 34, cy + 34], fill=(252, 251, 248, 255))

    # Asymmetric structural arm & flange on right
    draw.polygon([(275, 145), (465, 90), (495, 160), (300, 215)], fill=(43, 91, 132, 255))
    draw.ellipse([442, 108, 474, 140], fill=(252, 251, 248, 255))
    draw.rectangle([340, 240, 485, 315], fill=(196, 83, 45, 255))
    draw.polygon([(60, 60), (135, 60), (60, 135)], fill=(184, 134, 45, 255))
    return img


SAMPLE_IMAGES: List[str] = [
    "Drafting Reference Plate",
    "Bauhaus Geometric Study",
    "Industrial Blueprint Part",
]
