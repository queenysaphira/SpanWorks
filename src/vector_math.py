"""
Pure NumPy mathematical engine for the eight required vector operations in R2 and R3.
Each operation returns structured numerical results, KaTeX-ready LaTeX formulas,
step-by-step derivations, geometric interpretations, and algebraic verification checks.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
import math
import numpy as np


OPERATIONS: List[str] = [
    "Vector Addition",
    "Vector Subtraction",
    "Scalar Multiplication",
    "Dot Product",
    "Cross Product",
    "Vector Magnitude",
    "Angle Between Two Vectors",
    "Vector Projection",
]


VECTOR_PRESETS: Dict[str, Dict[str, object]] = {
    "Standard Example": {
        "a2": (3.0, 2.0),
        "b2": (1.0, 3.0),
        "a3": (3.0, 2.0, 1.0),
        "b3": (1.0, 3.0, 2.0),
        "k": 2.0,
        "note": "General non-orthogonal pair suitable for inspecting every operation.",
    },
    "Orthogonal Pair (90 deg)": {
        "a2": (3.0, 0.0),
        "b2": (0.0, 4.0),
        "a3": (2.0, -1.0, 2.0),
        "b3": (1.0, 2.0, 0.0),
        "k": 1.5,
        "note": "Perpendicular vectors with zero dot product and zero projection.",
    },
    "Obtuse Pair (> 90 deg)": {
        "a2": (3.0, 1.5),
        "b2": (-2.0, 2.5),
        "a3": (2.5, 1.0, -1.0),
        "b3": (-2.0, 1.5, 2.0),
        "k": -1.5,
        "note": "Vectors forming an obtuse angle with negative dot product and opposite projection.",
    },
    "Collinear / Parallel": {
        "a2": (2.0, 1.0),
        "b2": (4.0, 2.0),
        "a3": (2.0, 1.0, -1.0),
        "b3": (4.0, 2.0, -2.0),
        "k": 0.5,
        "note": "Parallel vectors demonstrating zero cross product and 0 deg angle.",
    },
    "3D Standard Basis": {
        "a2": (1.0, 0.0),
        "b2": (0.0, 1.0),
        "a3": (1.0, 0.0, 0.0),
        "b3": (0.0, 1.0, 0.0),
        "k": 3.0,
        "note": "Unit basis vectors i and j whose cross product produces k.",
    },
}


@dataclass
class VerificationCheck:
    label: str
    statement: str
    passed: bool


@dataclass
class VectorOperationResult:
    operation: str
    dim: int
    vec_a: np.ndarray
    vec_b: Optional[np.ndarray]
    scalar_k: Optional[float]
    result_vector: Optional[np.ndarray] = None
    result_scalar: Optional[float] = None
    secondary_vector: Optional[np.ndarray] = None  # e.g., unit vector or orthogonal rejection
    angle_deg: Optional[float] = None
    angle_rad: Optional[float] = None
    cos_theta: Optional[float] = None
    extra_metrics: List[Tuple[str, str]] = field(default_factory=list)
    formula_latex: str = ""
    substitution_latex: str = ""
    result_latex: str = ""
    interpretation: str = ""
    step_by_step: List[str] = field(default_factory=list)
    checks: List[VerificationCheck] = field(default_factory=list)
    warning: Optional[str] = None


def fmt(val: float, decimals: int = 4) -> str:
    """Format a number cleanly without trailing zeros or -0."""
    if abs(val) < 1e-11:
        val = 0.0
    rounded = round(float(val), decimals)
    if abs(rounded - round(rounded)) < 1e-9:
        return str(int(round(rounded)))
    return f"{rounded:.{decimals}f}".rstrip("0").rstrip(".")


def fmt_signed(val: float, decimals: int = 4) -> str:
    """Wrap negative values in parentheses for algebraic clarity in LaTeX."""
    s = fmt(val, decimals)
    return f"({s})" if val < -1e-11 else s


def vec_to_latex(v: np.ndarray, decimals: int = 4) -> str:
    entries = r" \\ ".join(fmt(x, decimals) for x in v)
    return r"\begin{bmatrix} " + entries + r" \end{bmatrix}"


def vec_to_tuple_str(v: np.ndarray, decimals: int = 4) -> str:
    return "(" + ", ".join(fmt(x, decimals) for x in v) + ")"


def _norm(v: np.ndarray) -> float:
    return float(np.linalg.norm(v))


def compute_vector_operation(
    operation: str,
    vec_a: List[float] | np.ndarray,
    vec_b: Optional[List[float] | np.ndarray] = None,
    scalar_k: float = 2.0,
) -> VectorOperationResult:
    """Compute any of the 8 vector operations with complete derivations and checks."""
    a = np.asarray(vec_a, dtype=float)
    dim = int(a.shape[0])
    b = np.asarray(vec_b, dtype=float) if vec_b is not None else None

    if operation == "Cross Product" and dim != 3:
        raise ValueError("Cross product is only defined for three-dimensional vectors.")

    if operation == "Vector Addition":
        assert b is not None
        r = a + b
        norm_a, norm_b, norm_r = _norm(a), _norm(b), _norm(r)
        comp_names = ["x", "y", "z"][:dim]
        formula = (
            r"\mathbf{r} = \mathbf{a} + \mathbf{b} = "
            + r"\begin{bmatrix} "
            + r" \\ ".join(f"a_{c} + b_{c}" for c in comp_names)
            + r" \end{bmatrix}"
        )
        subst = (
            r"\mathbf{r} = "
            + vec_to_latex(a)
            + " + "
            + vec_to_latex(b)
            + " = "
            + r"\begin{bmatrix} "
            + r" \\ ".join(f"{fmt(a[i])} + {fmt_signed(b[i])}" for i in range(dim))
            + r" \end{bmatrix}"
        )
        res_latex = r"\mathbf{a} + \mathbf{b} = " + vec_to_latex(r)
        tri_ok = norm_r <= (norm_a + norm_b + 1e-9)
        steps = [
            f"Align corresponding components of A = {vec_to_tuple_str(a)} and B = {vec_to_tuple_str(b)}.",
            *[
                f"Component {comp_names[i]}: {fmt(a[i])} + {fmt_signed(b[i])} = {fmt(r[i])}."
                for i in range(dim)
            ],
            f"Assemble resultant vector R = {vec_to_tuple_str(r)} with magnitude ||R|| = {fmt(norm_r)}.",
        ]
        interp = (
            f"Placing vector B at the tip of vector A reaches {vec_to_tuple_str(r)}. "
            f"Geometrically, R is the main diagonal of the parallelogram spanned by A and B."
        )
        checks = [
            VerificationCheck(
                "Triangle Inequality",
                f"||A + B|| = {fmt(norm_r)} <= ||A|| + ||B|| = {fmt(norm_a + norm_b)}",
                tri_ok,
            ),
            VerificationCheck(
                "Commutativity",
                f"A + B = B + A = {vec_to_tuple_str(r)}",
                bool(np.allclose(a + b, b + a)),
            ),
        ]
        return VectorOperationResult(
            operation=operation,
            dim=dim,
            vec_a=a,
            vec_b=b,
            scalar_k=None,
            result_vector=r,
            extra_metrics=[
                ("Resultant R", vec_to_tuple_str(r)),
                ("||R||", fmt(norm_r)),
                ("||A|| + ||B||", fmt(norm_a + norm_b)),
            ],
            formula_latex=formula,
            substitution_latex=subst,
            result_latex=res_latex,
            interpretation=interp,
            step_by_step=steps,
            checks=checks,
        )

    if operation == "Vector Subtraction":
        assert b is not None
        r = a - b
        dist = _norm(r)
        comp_names = ["x", "y", "z"][:dim]
        formula = (
            r"\mathbf{d} = \mathbf{a} - \mathbf{b} = \mathbf{a} + (-\mathbf{b}) = "
            + r"\begin{bmatrix} "
            + r" \\ ".join(f"a_{c} - b_{c}" for c in comp_names)
            + r" \end{bmatrix}"
        )
        subst = (
            r"\mathbf{d} = "
            + vec_to_latex(a)
            + " - "
            + vec_to_latex(b)
            + " = "
            + r"\begin{bmatrix} "
            + r" \\ ".join(f"{fmt(a[i])} - {fmt_signed(b[i])}" for i in range(dim))
            + r" \end{bmatrix}"
        )
        res_latex = r"\mathbf{a} - \mathbf{b} = " + vec_to_latex(r)
        steps = [
            f"Negate vector B to obtain -B = {vec_to_tuple_str(-b)}.",
            *[
                f"Component {comp_names[i]}: {fmt(a[i])} - {fmt_signed(b[i])} = {fmt(r[i])}."
                for i in range(dim)
            ],
            f"Resultant difference vector D = {vec_to_tuple_str(r)} has Euclidean length {fmt(dist)}.",
        ]
        interp = (
            f"Vector A - B represents the displacement pointing from the tip of B to the tip of A. "
            f"Its length ||A - B|| = {fmt(dist)} equals the Euclidean distance between endpoints A and B."
        )
        checks = [
            VerificationCheck(
                "Reconstruction Identity",
                f"B + (A - B) = {vec_to_tuple_str(b + r)} = A",
                bool(np.allclose(b + r, a)),
            ),
            VerificationCheck(
                "Endpoint Distance",
                f"d(A, B) = ||A - B|| = {fmt(dist)}",
                True,
            ),
        ]
        return VectorOperationResult(
            operation=operation,
            dim=dim,
            vec_a=a,
            vec_b=b,
            scalar_k=None,
            result_vector=r,
            secondary_vector=-b,
            extra_metrics=[
                ("Difference A - B", vec_to_tuple_str(r)),
                ("Distance ||A - B||", fmt(dist)),
                ("Negated -B", vec_to_tuple_str(-b)),
            ],
            formula_latex=formula,
            substitution_latex=subst,
            result_latex=res_latex,
            interpretation=interp,
            step_by_step=steps,
            checks=checks,
        )

    if operation == "Scalar Multiplication":
        k = float(scalar_k)
        r = k * a
        norm_a, norm_r = _norm(a), _norm(r)
        comp_names = ["x", "y", "z"][:dim]
        formula = (
            r"\mathbf{r} = k\mathbf{a} = "
            + r"\begin{bmatrix} "
            + r" \\ ".join(rf"k \cdot a_{c}" for c in comp_names)
            + r" \end{bmatrix}"
        )
        subst = (
            rf"\mathbf{{r}} = {fmt_signed(k)} \cdot "
            + vec_to_latex(a)
            + " = "
            + r"\begin{bmatrix} "
            + r" \\ ".join(rf"{fmt_signed(k)} \cdot {fmt_signed(a[i])}" for i in range(dim))
            + r" \end{bmatrix}"
        )
        res_latex = rf"{fmt(k)}\mathbf{{a}} = " + vec_to_latex(r)

        if abs(k) < 1e-11:
            behavior = "collapses A into the zero vector at the origin"
        elif abs(k - 1.0) < 1e-11:
            behavior = "leaves vector A unchanged in both length and direction"
        elif abs(k + 1.0) < 1e-11:
            behavior = "reverses the direction of A while keeping its length identical"
        elif k > 1.0:
            behavior = f"stretches A by a factor of {fmt(k)} in the same direction"
        elif 0.0 < k < 1.0:
            behavior = f"compresses A to {fmt(k * 100, 1)}% of its original length in the same direction"
        elif k < -1.0:
            behavior = f"reverses the direction of A and stretches its length by {fmt(abs(k))}x"
        else:
            behavior = f"reverses the direction of A and compresses its length to {fmt(abs(k) * 100, 1)}%"

        steps = [
            f"Multiply each component of A = {vec_to_tuple_str(a)} by scalar k = {fmt(k)}.",
            *[
                f"Component {comp_names[i]}: {fmt(k)} * {fmt_signed(a[i])} = {fmt(r[i])}."
                for i in range(dim)
            ],
            f"Magnitude scales by |k|: ||kA|| = |{fmt(k)}| * {fmt(norm_a)} = {fmt(norm_r)}.",
        ]
        interp = (
            f"Multiplying by k = {fmt(k)} {behavior}. "
            f"The scaled vector stays on the same line (1D span) defined by A."
        )
        checks = [
            VerificationCheck(
                "Norm Homogeneity",
                f"||kA|| = {fmt(norm_r)} = |k| * ||A|| = {fmt(abs(k) * norm_a)}",
                bool(math.isclose(norm_r, abs(k) * norm_a, rel_tol=1e-7, abs_tol=1e-9)),
            ),
        ]
        return VectorOperationResult(
            operation=operation,
            dim=dim,
            vec_a=a,
            vec_b=None,
            scalar_k=k,
            result_vector=r,
            extra_metrics=[
                ("Scaled kA", vec_to_tuple_str(r)),
                ("||A||", fmt(norm_a)),
                ("||kA||", fmt(norm_r)),
                ("Scale Factor |k|", fmt(abs(k))),
            ],
            formula_latex=formula,
            substitution_latex=subst,
            result_latex=res_latex,
            interpretation=interp,
            step_by_step=steps,
            checks=checks,
        )

    if operation == "Dot Product":
        assert b is not None
        dot_val = float(np.dot(a, b))
        norm_a, norm_b = _norm(a), _norm(b)
        comp_names = ["x", "y", "z"][:dim]
        formula = (
            r"\mathbf{a} \cdot \mathbf{b} = "
            + " + ".join(f"a_{c} b_{c}" for c in comp_names)
            + r" = \|\mathbf{a}\|\|\mathbf{b}\|\cos\theta"
        )
        terms = [rf"{fmt_signed(a[i])} \cdot {fmt_signed(b[i])}" for i in range(dim)]
        products = [a[i] * b[i] for i in range(dim)]
        subst = (
            r"\mathbf{a} \cdot \mathbf{b} = "
            + " + ".join(terms)
            + " = "
            + " + ".join(fmt_signed(p) for p in products)
        )
        res_latex = rf"\mathbf{{a}} \cdot \mathbf{{b}} = {fmt(dot_val)}"

        angle_deg = None
        angle_rad = None
        cos_theta = None
        if norm_a > 1e-12 and norm_b > 1e-12:
            cos_theta = float(np.clip(dot_val / (norm_a * norm_b), -1.0, 1.0))
            angle_rad = float(math.acos(cos_theta))
            angle_deg = float(math.degrees(angle_rad))
            if abs(dot_val) < 1e-9:
                relation = "Orthogonal (90 deg)"
            elif dot_val > 0:
                relation = f"Acute ({fmt(angle_deg, 2)} deg)"
            else:
                relation = f"Obtuse ({fmt(angle_deg, 2)} deg)"
        else:
            relation = "Zero-vector pair"

        steps = [
            "Multiply corresponding components of A and B pairwise:",
            *[
                f"{comp_names[i]}-term: {fmt(a[i])} * {fmt_signed(b[i])} = {fmt(products[i])}."
                for i in range(dim)
            ],
            f"Sum all products: {' + '.join(fmt_signed(p) for p in products)} = {fmt(dot_val)}.",
        ]
        if angle_deg is not None:
            interp = (
                f"The dot product is a scalar ({fmt(dot_val)}) measuring directional alignment. "
                f"Because A . B is {'zero' if abs(dot_val) < 1e-9 else ('positive' if dot_val > 0 else 'negative')}, "
                f"vectors A and B form an {relation.lower()} relationship."
            )
        else:
            interp = "At least one input is the zero vector, so the dot product is identically 0."

        cs_bound = norm_a * norm_b
        checks = [
            VerificationCheck(
                "Cauchy-Schwarz Inequality",
                f"|A . B| = {fmt(abs(dot_val))} <= ||A|| ||B|| = {fmt(cs_bound)}",
                abs(dot_val) <= cs_bound + 1e-9,
            ),
            VerificationCheck(
                "Symmetry",
                f"A . B = B . A = {fmt(dot_val)}",
                bool(math.isclose(float(np.dot(a, b)), float(np.dot(b, a)))),
            ),
        ]
        return VectorOperationResult(
            operation=operation,
            dim=dim,
            vec_a=a,
            vec_b=b,
            scalar_k=None,
            result_scalar=dot_val,
            angle_deg=angle_deg,
            angle_rad=angle_rad,
            cos_theta=cos_theta,
            extra_metrics=[
                ("Dot Product A . B", fmt(dot_val)),
                ("Alignment", relation),
                ("||A|| * ||B||", fmt(cs_bound)),
            ],
            formula_latex=formula,
            substitution_latex=subst,
            result_latex=res_latex,
            interpretation=interp,
            step_by_step=steps,
            checks=checks,
        )

    if operation == "Cross Product":
        assert b is not None
        r = np.cross(a, b)
        area = _norm(r)
        formula = (
            r"\begin{aligned}"
            r"\mathbf{a} \times \mathbf{b} &= \begin{vmatrix} "
            r"\mathbf{i} & \mathbf{j} & \mathbf{k} \\ "
            r"a_x & a_y & a_z \\ b_x & b_y & b_z \end{vmatrix} \\[6pt]"
            r"&= \begin{bmatrix} a_y b_z - a_z b_y \\ a_z b_x - a_x b_z \\ a_x b_y - a_y b_x \end{bmatrix}"
            r"\end{aligned}"
        )
        subst = (
            r"\mathbf{a} \times \mathbf{b} = \begin{bmatrix} "
            + rf"{fmt_signed(a[1])}\cdot{fmt_signed(b[2])} - {fmt_signed(a[2])}\cdot{fmt_signed(b[1])} \\ "
            + rf"{fmt_signed(a[2])}\cdot{fmt_signed(b[0])} - {fmt_signed(a[0])}\cdot{fmt_signed(b[2])} \\ "
            + rf"{fmt_signed(a[0])}\cdot{fmt_signed(b[1])} - {fmt_signed(a[1])}\cdot{fmt_signed(b[0])}"
            + r" \end{bmatrix}"
        )
        res_latex = r"\mathbf{a} \times \mathbf{b} = " + vec_to_latex(r)

        dot_ra = float(np.dot(r, a))
        dot_rb = float(np.dot(r, b))
        is_parallel = area < 1e-9

        steps = [
            "Expand the 3x3 determinant along the top basis row (i, j, k):",
            f"i-component: ({fmt(a[1])} * {fmt(b[2])}) - ({fmt(a[2])} * {fmt(b[1])}) = {fmt(r[0])}.",
            f"j-component: ({fmt(a[2])} * {fmt(b[0])}) - ({fmt(a[0])} * {fmt(b[2])}) = {fmt(r[1])}.",
            f"k-component: ({fmt(a[0])} * {fmt(b[1])}) - ({fmt(a[1])} * {fmt(b[0])}) = {fmt(r[2])}.",
            f"Magnitude ||A x B|| = {fmt(area)}, equal to the area of the parallelogram spanned by A and B.",
        ]
        if is_parallel:
            interp = (
                "The cross product is the zero vector (0, 0, 0), meaning A and B are collinear (parallel or anti-parallel) "
                "and span a degenerate parallelogram with area 0."
            )
        else:
            interp = (
                f"Vector A x B = {vec_to_tuple_str(r)} is perpendicular to the plane spanned by A and B "
                f"following the right-hand rule. Its length {fmt(area)} equals the exact area of the shaded parallelogram."
            )
        checks = [
            VerificationCheck(
                "Orthogonal to A",
                f"(A x B) . A = {fmt(dot_ra)}",
                abs(dot_ra) < 1e-8,
            ),
            VerificationCheck(
                "Orthogonal to B",
                f"(A x B) . B = {fmt(dot_rb)}",
                abs(dot_rb) < 1e-8,
            ),
            VerificationCheck(
                "Anti-Commutativity",
                f"B x A = -(A x B) = {vec_to_tuple_str(-r)}",
                bool(np.allclose(np.cross(b, a), -r)),
            ),
        ]
        return VectorOperationResult(
            operation=operation,
            dim=3,
            vec_a=a,
            vec_b=b,
            scalar_k=None,
            result_vector=r,
            result_scalar=area,
            extra_metrics=[
                ("Cross Product A x B", vec_to_tuple_str(r)),
                ("Parallelogram Area ||A x B||", fmt(area)),
                ("Orientation", "Collinear (Zero)" if is_parallel else "Right-Hand Normal"),
            ],
            formula_latex=formula,
            substitution_latex=subst,
            result_latex=res_latex,
            interpretation=interp,
            step_by_step=steps,
            checks=checks,
        )

    if operation == "Vector Magnitude":
        norm_l2 = _norm(a)
        norm_l1 = float(np.sum(np.abs(a)))
        norm_linf = float(np.max(np.abs(a)))
        comp_names = ["x", "y", "z"][:dim]
        sq_sum = float(np.sum(a ** 2))
        formula = (
            r"\|\mathbf{a}\| = \sqrt{"
            + " + ".join(f"a_{c}^2" for c in comp_names)
            + r"}, \qquad \hat{\mathbf{a}} = \frac{\mathbf{a}}{\|\mathbf{a}\|}"
        )
        subst = (
            r"\|\mathbf{a}\| = \sqrt{"
            + " + ".join(f"{fmt_signed(a[i])}^2" for i in range(dim))
            + rf"}} = \sqrt{{{fmt(sq_sum)}}}"
        )
        unit_vec = a / norm_l2 if norm_l2 > 1e-12 else None
        if unit_vec is not None:
            res_latex = rf"\|\mathbf{{a}}\| = {fmt(norm_l2)}, \qquad \hat{{\mathbf{{a}}}} = " + vec_to_latex(unit_vec)
        else:
            res_latex = r"\|\mathbf{a}\| = 0 \quad (\text{unit vector undefined for } \mathbf{0})"

        steps = [
            f"Square each component of A = {vec_to_tuple_str(a)}: "
            + ", ".join(f"{fmt(a[i])}^2 = {fmt(a[i] ** 2)}" for i in range(dim))
            + ".",
            f"Sum the squared components: {fmt(sq_sum)}.",
            f"Take the square root: ||A|| = sqrt({fmt(sq_sum)}) = {fmt(norm_l2)}.",
            (
                f"Normalize to obtain unit direction vector a_hat = A / ||A|| = {vec_to_tuple_str(unit_vec)}."
                if unit_vec is not None
                else "Because ||A|| = 0, no unit direction vector exists."
            ),
        ]
        interp = (
            f"The Euclidean magnitude ||A|| = {fmt(norm_l2)} measures the straight-line distance from the origin "
            f"to {vec_to_tuple_str(a)}. "
            + (
                f"Dividing by its length isolates pure direction as the unit vector {vec_to_tuple_str(unit_vec)}."
                if unit_vec is not None
                else "A zero vector has zero length and no defined direction."
            )
        )
        checks = [
            VerificationCheck(
                "Pythagorean Identity",
                f"||A||^2 = {fmt(norm_l2 ** 2)} = A . A = {fmt(sq_sum)}",
                bool(math.isclose(norm_l2 ** 2, sq_sum, rel_tol=1e-7, abs_tol=1e-9)),
            ),
        ]
        if unit_vec is not None:
            checks.append(
                VerificationCheck(
                    "Unit Normalization",
                    f"||a_hat|| = {fmt(_norm(unit_vec))}",
                    bool(math.isclose(_norm(unit_vec), 1.0, abs_tol=1e-8)),
                )
            )
        return VectorOperationResult(
            operation=operation,
            dim=dim,
            vec_a=a,
            vec_b=None,
            scalar_k=None,
            result_scalar=norm_l2,
            secondary_vector=unit_vec,
            extra_metrics=[
                ("Euclidean Norm ||A|| (L2)", fmt(norm_l2)),
                ("Unit Vector a_hat", vec_to_tuple_str(unit_vec) if unit_vec is not None else "Undefined"),
                ("Manhattan Norm (L1)", fmt(norm_l1)),
                ("Max Norm (L_inf)", fmt(norm_linf)),
            ],
            formula_latex=formula,
            substitution_latex=subst,
            result_latex=res_latex,
            interpretation=interp,
            step_by_step=steps,
            checks=checks,
            warning="Zero vector has no unit direction vector." if unit_vec is None else None,
        )

    if operation == "Angle Between Two Vectors":
        assert b is not None
        norm_a, norm_b = _norm(a), _norm(b)
        dot_val = float(np.dot(a, b))
        formula = r"\theta = \arccos\!\left(\frac{\mathbf{a} \cdot \mathbf{b}}{\|\mathbf{a}\|\,\|\mathbf{b}\|}\right)"
        if norm_a < 1e-12 or norm_b < 1e-12:
            return VectorOperationResult(
                operation=operation,
                dim=dim,
                vec_a=a,
                vec_b=b,
                scalar_k=None,
                formula_latex=formula,
                substitution_latex=r"\text{Denominator } \|\mathbf{a}\|\|\mathbf{b}\| = 0",
                result_latex=r"\theta \text{ is undefined (zero vector input)}",
                interpretation="The angle between two vectors requires both A and B to be non-zero.",
                step_by_step=["One or both vectors have magnitude 0, causing division by zero in the cosine formula."],
                extra_metrics=[("Angle (deg)", "Undefined"), ("Angle (rad)", "Undefined"), ("cos(theta)", "Undefined")],
                warning="Set both Vector A and Vector B to non-zero values to compute the angle.",
            )

        cos_theta = float(np.clip(dot_val / (norm_a * norm_b), -1.0, 1.0))
        angle_rad = float(math.acos(cos_theta))
        angle_deg = float(math.degrees(angle_rad))
        subst = (
            rf"\cos\theta = \frac{{{fmt(dot_val)}}}{{{fmt(norm_a)} \cdot {fmt(norm_b)}}} = {fmt(cos_theta)}"
            rf" \implies \theta = \arccos({fmt(cos_theta)})"
        )
        res_latex = rf"\theta = {fmt(angle_deg, 2)}^\circ = {fmt(angle_rad, 4)}\text{{ rad}}"

        if angle_deg < 1e-4:
            cls = "Parallel (same direction)"
        elif abs(angle_deg - 90.0) < 1e-4:
            cls = "Orthogonal (perpendicular)"
        elif abs(angle_deg - 180.0) < 1e-4:
            cls = "Anti-parallel (opposite direction)"
        elif angle_deg < 90.0:
            cls = "Acute angle"
        else:
            cls = "Obtuse angle"

        steps = [
            f"Compute dot product: A . B = {fmt(dot_val)}.",
            f"Compute individual lengths: ||A|| = {fmt(norm_a)} and ||B|| = {fmt(norm_b)}.",
            f"Evaluate cosine ratio: cos(theta) = {fmt(dot_val)} / ({fmt(norm_a)} * {fmt(norm_b)}) = {fmt(cos_theta)}.",
            f"Apply inverse cosine: theta = arccos({fmt(cos_theta)}) = {fmt(angle_rad, 4)} rad = {fmt(angle_deg, 2)} deg.",
        ]
        interp = (
            f"The smallest non-negative angle between A and B in their shared plane is {fmt(angle_deg, 2)} deg "
            f"({cls.lower()})."
        )
        checks = [
            VerificationCheck(
                "Dot Product Reconstruction",
                f"||A|| ||B|| cos(theta) = {fmt(norm_a * norm_b * math.cos(angle_rad))} = A . B ({fmt(dot_val)})",
                bool(math.isclose(norm_a * norm_b * math.cos(angle_rad), dot_val, rel_tol=1e-6, abs_tol=1e-8)),
            ),
            VerificationCheck(
                "Valid Range",
                f"0 deg <= {fmt(angle_deg, 2)} deg <= 180 deg",
                0.0 <= angle_deg <= 180.0 + 1e-9,
            ),
        ]
        return VectorOperationResult(
            operation=operation,
            dim=dim,
            vec_a=a,
            vec_b=b,
            scalar_k=None,
            result_scalar=angle_deg,
            angle_deg=angle_deg,
            angle_rad=angle_rad,
            cos_theta=cos_theta,
            extra_metrics=[
                ("Angle (degrees)", f"{fmt(angle_deg, 2)} deg"),
                ("Angle (radians)", f"{fmt(angle_rad, 4)} rad"),
                ("cos(theta)", fmt(cos_theta)),
                ("Classification", cls),
            ],
            formula_latex=formula,
            substitution_latex=subst,
            result_latex=res_latex,
            interpretation=interp,
            step_by_step=steps,
            checks=checks,
        )

    if operation == "Vector Projection":
        assert b is not None
        norm_b_sq = float(np.dot(b, b))
        norm_b = math.sqrt(norm_b_sq)
        formula = (
            r"\operatorname{proj}_{\mathbf{b}}\mathbf{a} = "
            r"\left(\frac{\mathbf{a}\cdot\mathbf{b}}{\|\mathbf{b}\|^2}\right)\mathbf{b}, "
            r"\qquad \mathbf{a}_\perp = \mathbf{a} - \operatorname{proj}_{\mathbf{b}}\mathbf{a}"
        )
        if norm_b_sq < 1e-12:
            return VectorOperationResult(
                operation=operation,
                dim=dim,
                vec_a=a,
                vec_b=b,
                scalar_k=None,
                formula_latex=formula,
                substitution_latex=r"\|\mathbf{b}\|^2 = 0",
                result_latex=r"\operatorname{proj}_{\mathbf{b}}\mathbf{a} \text{ is undefined (zero target vector } \mathbf{b}\text{)}",
                interpretation="Projection onto B requires a non-zero target vector B to define a direction line.",
                step_by_step=["Vector B is the zero vector, so division by ||B||^2 is undefined."],
                extra_metrics=[("Projection", "Undefined"), ("Scalar Comp", "Undefined")],
                warning="Set Vector B to a non-zero vector to compute the projection of A onto B.",
            )

        dot_ab = float(np.dot(a, b))
        factor = dot_ab / norm_b_sq
        proj = factor * b
        perp = a - proj
        comp_scalar = dot_ab / norm_b
        ortho_dot = float(np.dot(proj, perp))

        subst = (
            rf"\operatorname{{proj}}_{{\mathbf{{b}}}}\mathbf{{a}} = "
            rf"\frac{{{fmt(dot_ab)}}}{{{fmt(norm_b_sq)}}} \cdot "
            + vec_to_latex(b)
            + rf" = {fmt(factor)} \cdot "
            + vec_to_latex(b)
        )
        res_latex = (
            r"\operatorname{proj}_{\mathbf{b}}\mathbf{a} = "
            + vec_to_latex(proj)
            + r", \qquad \mathbf{a}_\perp = "
            + vec_to_latex(perp)
        )
        steps = [
            f"Compute dot product A . B = {fmt(dot_ab)} and squared norm ||B||^2 = {fmt(norm_b_sq)}.",
            f"Compute projection multiplier alpha = (A . B) / ||B||^2 = {fmt(factor)}.",
            f"Scale B by alpha: proj_B(A) = {vec_to_tuple_str(proj)}.",
            f"Compute orthogonal remainder: A_perp = A - proj_B(A) = {vec_to_tuple_str(perp)}.",
            f"Signed scalar component along B: comp_B(A) = (A . B) / ||B|| = {fmt(comp_scalar)}.",
        ]
        direction_note = (
            "in the same direction as B"
            if comp_scalar > 1e-9
            else ("in the opposite direction of B" if comp_scalar < -1e-9 else "at the origin because A is orthogonal to B")
        )
        interp = (
            f"Vector A decomposes uniquely into a component {vec_to_tuple_str(proj)} lying along the line of B "
            f"({direction_note}) and a perpendicular component {vec_to_tuple_str(perp)}."
        )
        pyth_lhs = _norm(proj) ** 2 + _norm(perp) ** 2
        pyth_rhs = _norm(a) ** 2
        checks = [
            VerificationCheck(
                "Orthogonal Decomposition",
                f"proj_B(A) . A_perp = {fmt(ortho_dot)}",
                abs(ortho_dot) < 1e-8,
            ),
            VerificationCheck(
                "Pythagorean Theorem",
                f"||proj||^2 + ||A_perp||^2 = {fmt(pyth_lhs)} = ||A||^2 ({fmt(pyth_rhs)})",
                bool(math.isclose(pyth_lhs, pyth_rhs, rel_tol=1e-6, abs_tol=1e-8)),
            ),
            VerificationCheck(
                "Exact Reconstruction",
                f"proj_B(A) + A_perp = {vec_to_tuple_str(proj + perp)} = A",
                bool(np.allclose(proj + perp, a)),
            ),
        ]
        return VectorOperationResult(
            operation=operation,
            dim=dim,
            vec_a=a,
            vec_b=b,
            scalar_k=None,
            result_vector=proj,
            result_scalar=comp_scalar,
            secondary_vector=perp,
            extra_metrics=[
                ("proj_B(A)", vec_to_tuple_str(proj)),
                ("Scalar comp_B(A)", fmt(comp_scalar)),
                ("Orthogonal A_perp", vec_to_tuple_str(perp)),
                ("||A_perp|| (Distance to span B)", fmt(_norm(perp))),
            ],
            formula_latex=formula,
            substitution_latex=subst,
            result_latex=res_latex,
            interpretation=interp,
            step_by_step=steps,
            checks=checks,
        )

    raise ValueError(f"Unsupported vector operation: {operation}")
