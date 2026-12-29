"""
Pure-Python PDF calculation sheet generator using fpdf2 + Matplotlib plot PNG.
Produces a clean, printable academic worksheet containing inputs, step-by-step
calculations, verification checks, and the vector graph.
"""

from __future__ import annotations

from io import BytesIO
from fpdf import FPDF

from config import APP_INFO, format_group_meta
from src.vector_math import VectorOperationResult, fmt, vec_to_tuple_str
from src.vector_plots import render_vector_matplotlib_png


def _ascii_safe(text: str) -> str:
    """Keep text strictly Latin-1 safe for built-in PDF Helvetica/Courier fonts."""
    replacements = {
        "\u2014": "-",
        "\u2013": "-",
        "\u2264": "<=",
        "\u2265": ">=",
        "\u00b0": " deg",
        "\u00d7": "x",
        "\u22c5": ".",
        "\u22a5": "_perp",
        "\u2192": "->",
    }
    for src, dst in replacements.items():
        text = text.replace(src, dst)
    return text.encode("latin-1", errors="replace").decode("latin-1")


def generate_vector_pdf_report(res: VectorOperationResult) -> bytes:
    """Build an A4 calculation sheet PDF for the active vector operation."""
    pdf = FPDF(orientation="P", unit="mm", format="A4")
    pdf.set_margins(15, 15, 15)
    pdf.set_auto_page_break(auto=True, margin=16)
    pdf.add_page()

    # Header bar (Obsidian Slate + Precision Teal accent rule)
    pdf.set_fill_color(15, 23, 42)
    pdf.rect(0, 0, 210, 23, style="F")
    pdf.set_fill_color(13, 148, 136)
    pdf.rect(0, 23, 210, 1.8, style="F")
    pdf.set_xy(15, 6)
    pdf.set_font("Helvetica", "B", 14)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(0, 7, _ascii_safe(f"{APP_INFO['name']}  |  Linear Algebra Calculation Sheet"), new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 9)
    pdf.set_text_color(224, 236, 231)
    pdf.cell(
        0,
        5,
        _ascii_safe(
            f"{APP_INFO['course']} ({APP_INFO['institution']}) - {format_group_meta()} | {res.operation} ({res.dim}D)"
        ),
        new_x="LMARGIN",
        new_y="NEXT",
    )

    pdf.ln(8)
    pdf.set_text_color(24, 28, 27)

    # Operation heading
    pdf.set_font("Helvetica", "B", 13)
    pdf.cell(0, 8, _ascii_safe(f"{res.operation}  [{res.dim}D Space]"), new_x="LMARGIN", new_y="NEXT")
    pdf.set_draw_color(220, 215, 204)
    pdf.line(15, pdf.get_y(), 195, pdf.get_y())
    pdf.ln(4)

    # Input summary
    pdf.set_fill_color(247, 245, 240)
    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(0, 7, "  1. Inputs", fill=True, new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Courier", "", 10)
    pdf.ln(1)
    pdf.cell(0, 6, _ascii_safe(f"  Vector A  = {vec_to_tuple_str(res.vec_a)}"), new_x="LMARGIN", new_y="NEXT")
    if res.vec_b is not None:
        pdf.cell(0, 6, _ascii_safe(f"  Vector B  = {vec_to_tuple_str(res.vec_b)}"), new_x="LMARGIN", new_y="NEXT")
    if res.scalar_k is not None:
        pdf.cell(0, 6, _ascii_safe(f"  Scalar k  = {fmt(res.scalar_k)}"), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)

    # Results & Key Metrics
    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(0, 7, "  2. Computed Results", fill=True, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(1)
    pdf.set_font("Courier", "", 10)
    for label, value in res.extra_metrics:
        pdf.cell(0, 6, _ascii_safe(f"  {label:<30}: {value}"), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)

    # Step-by-step derivation
    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(0, 7, "  3. Step-by-Step Procedure", fill=True, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(1)
    pdf.set_font("Helvetica", "", 9.5)
    for idx, step in enumerate(res.step_by_step, start=1):
        pdf.multi_cell(0, 5.5, _ascii_safe(f"  {idx}. {step}"), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)

    # Geometric interpretation
    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(0, 7, "  4. Geometric Interpretation", fill=True, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(1)
    pdf.set_font("Helvetica", "", 9.5)
    pdf.multi_cell(0, 5.5, _ascii_safe(res.interpretation), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)

    # Algebraic checks
    if res.checks:
        pdf.set_font("Helvetica", "B", 10)
        pdf.cell(0, 7, "  5. Algebraic Verification", fill=True, new_x="LMARGIN", new_y="NEXT")
        pdf.ln(1)
        pdf.set_font("Courier", "", 9)
        for chk in res.checks:
            status = "[PASS]" if chk.passed else "[NOTE]"
            pdf.multi_cell(0, 5.5, _ascii_safe(f"  {status} {chk.label}: {chk.statement}"), new_x="LMARGIN", new_y="NEXT")
        pdf.ln(3)

    # Embed Matplotlib plot
    png_bytes = render_vector_matplotlib_png(res)
    if pdf.get_y() > 178:
        pdf.add_page()
    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(0, 7, "  6. Graphical Visualization", fill=True, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)
    img_stream = BytesIO(png_bytes)
    pdf.image(img_stream, x=28, w=154)

    return bytes(pdf.output())
