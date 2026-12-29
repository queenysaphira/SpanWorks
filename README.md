# SpanWorks — Linear Algebra Computation & Transformation Tool

Interactive web application developed in Python and Streamlit for the **Linear Algebra Final Project** at President University (**Group 3** · Industrial Engineering, Batch 2025, Class 3).

## Team Members
- Queeny Saphira (`004202500085`)
- Ailsa Chiara Damayanti (`004202500070`)
- Faith Kenneth Kabes (`004202500041`)

## Features

### 1. Vector Operations and Visualization
Supports interactive 2D ($\mathbb{R}^2$) and 3D ($\mathbb{R}^3$) computation and Plotly visualization for all eight required operations:
- Vector Addition (parallelogram span & triangle inequality check)
- Vector Subtraction (displacement vector & Euclidean distance)
- Scalar Multiplication (span line & norm homogeneity check)
- Dot Product (projection drop, angle classification & Cauchy-Schwarz check)
- Cross Product (automatically locked to 3D with shaded parallelogram area & orthogonality verification)
- Vector Magnitude (Euclidean $L_2$, Manhattan $L_1$, Max $L_\infty$, and unit direction vector $\hat{a}$)
- Angle Between Two Vectors (degrees, radians, $\cos\theta$, and geometric arc in 2D/3D)
- Vector Projection (orthogonal decomposition $\text{proj}_b(a) + a_\perp = a$ with right-angle verification)

Each operation displays step-by-step LaTeX derivations, geometric interpretations, and exports an A4 PDF calculation sheet.

### 2. Geometric Transformations
Demonstrates matrix-based image transformations in centered Cartesian coordinates using $3 \times 3$ homogeneous matrices and vectorized inverse bilinear mapping:
- Rotation
- Scaling (uniform or independent axes)
- Reflection (X-axis, Y-axis, Origin, $y = x$, $y = -x$)
- Shearing (horizontal and vertical composition $M = H_y H_x$)
- Translation (affine shift with dashed original reference frame)
- **Composite Pipeline Mode:** Chain up to 4 transformations sequentially and reverse step order to verify non-commutativity ($M_2 M_1 \neq M_1 M_2$).

Includes image upload (PNG, JPG, JPEG, WEBP), three built-in geometric sample plates, downloadable PNG outputs, determinant/area/orientation analysis, corner coordinate mapping tables, and an interactive coordinate-plane plot showing transformed basis vectors ($\hat{e}_1', \hat{e}_2'$).

## Local Setup

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Project Structure

```text
.
├── app.py                  # Main Streamlit entry point
├── config.py               # Central group, branding, and team configuration
├── requirements.txt        # Python dependencies
├── .streamlit/config.toml  # Theme and server configuration
└── src/
    ├── styles.py           # Custom CSS styling
    ├── vector_math.py      # Vector algebra engine and verification checks
    ├── vector_plots.py     # Plotly 2D/3D plots and Matplotlib PDF plot renderer
    ├── transform_engine.py # 3x3 homogeneous matrices and inverse-bilinear image warping
    ├── transform_plots.py  # Coordinate-plane frame and basis-vector visualization
    ├── pdf_export.py       # Printable PDF calculation sheet generator
    └── pages/
        ├── home.py         # Overview & team roster
        ├── vectors.py      # Vector Operations and Visualization view
        └── transforms.py   # Geometric Transformations view
```
