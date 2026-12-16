"""STEM Pocket Lab — mobile-first Streamlit application.

The UI uses native Streamlit components, without custom CSS, JavaScript,
third-party UI widgets or hidden/modified Streamlit controls.
"""
import streamlit as st

from calculations import registry, calculate, fmt
from visualizations import (
    PLOT_LOCK, PLOT_OPTIONS, formula_plot, trig_plot, surface, projectile_3d,
)
import matplotlib.pyplot as plt

st.set_page_config(
    page_title="STEM Pocket Lab",
    page_icon="⚛️",
    layout="centered",
    initial_sidebar_state="collapsed",
)

def render_figure(factory, key, camera=None):
    """Render a native chart; close Matplotlib figures after display."""
    with PLOT_LOCK:
        fig = factory()
        if fig is None:
            return
        if isinstance(fig, plt.Figure):
            try:
                if camera is not None:
                    for ax in fig.axes:
                        if hasattr(ax, "view_init"):
                            ax.view_init(elev=camera[0], azim=camera[1])
                st.pyplot(fig, width="stretch")
            finally:
                plt.close(fig)
        else:
            st.plotly_chart(
                fig, width="stretch", height=380, key=key,
                config={"responsive": True, "displaylogo": False},
            )

def display_result(info):
    st.subheader("Result")
    with st.container(border=True):
        result = info["result"]
        if isinstance(result, dict):
            for label, value in result.items():
                st.caption(label.replace("_", " ").capitalize())
                st.write(fmt(value))
        else:
            st.write(fmt(result) + (f" {info['unit']}" if info["unit"] else ""))
        st.caption("Substitution")
        st.write(info["substituted"])

def calculator_page():
    subject = st.selectbox("Subject", list(registry), key="calc_subject")
    name = st.selectbox(
        "Formula", list(registry[subject]), key=f"formula::{subject}",
    )
    spec = registry[subject][name]
    st.markdown("**Formula**")
    st.write(spec["formula"])
    if spec["note"]:
        st.caption(spec["note"])

    # A form batches numeric input changes, especially useful on phones.
    identity = (subject, name)
    if st.session_state.get("last_identity") != identity:
        st.session_state.pop("last_calculation", None)
        st.session_state["last_identity"] = identity
    values = {}
    with st.form(f"calc::{subject}::{name}", border=False):
        for f in spec["fields"]:
            label = f["label"] + (f" ({f['unit']})" if f["unit"] else "")
            key = f"input::{subject}::{name}::{f['key']}"
            if f["kind"] == "text":
                values[f["key"]] = st.text_input(label, value=f["default"], key=key)
            else:
                values[f["key"]] = st.number_input(
                    label, value=float(f["default"]), format="%.10g", key=key
                )
        submitted = st.form_submit_button(
            "Calculate", type="primary", width="stretch"
        )
    if submitted:
        try:
            info = calculate(subject, name, **values)
            st.session_state["last_calculation"] = (identity, info, None)
        except (ValueError, TypeError, ArithmeticError) as ex:
            st.session_state["last_calculation"] = (identity, None, str(ex))

    saved = st.session_state.get("last_calculation")
    if saved and saved[0] == identity:
        if saved[2] is not None:
            st.error(f"Check your inputs: {saved[2]}")
        else:
            info = saved[1]
            display_result(info)
            if info["plot"]:
                show = st.checkbox("Show graph", value=True, key=f"graph::{subject}::{name}")
                if show:
                    try:
                        render_figure(lambda: formula_plot(info), key="formula_graph")
                    except (ValueError, TypeError, ArithmeticError) as ex:
                        st.warning(f"The calculation succeeded, but the graph could not be drawn: {ex}")
    else:
        st.caption("Enter your values and select Calculate.")

def visualization_page():
    kind = st.selectbox("Scientific plot", PLOT_OPTIONS, key="lab_plot")
    is_2d = kind == "Sine, cosine and tangent"
    is_projectile = kind == "3D projectile"
    scale, frequency, speed, elevation, azimuth = 1.0, 1.0, 20, 45, 35
    camera = None
    if is_projectile:
        speed = st.slider("Launch speed (m/s)", 5, 50, 20)
        elevation = st.slider("Launch elevation (°)", 5, 85, 45)
        azimuth = st.slider("Launch azimuth (°)", 0, 360, 35)
        st.caption("Constant gravity; no air resistance; equal launch and landing heights.")
    else:
        scale = st.slider("Amplitude" if is_2d else "Scale", 0.2, 3.0, 1.0, 0.2)
        if kind in ("Sine, cosine and tangent", "Trigonometric surface", "Gaussian"):
            frequency = st.slider("Frequency" if kind != "Gaussian" else "Shape parameter", 0.5, 4.0, 1.0, 0.5)

    static = False
    if not is_2d:
        static = st.checkbox("Use static 3D preview", help="Alternative for phones where interactive WebGL is slow.")
        if static:
            camera = (st.slider("View elevation (°)", -30, 85, 25),
                      st.slider("View rotation (°)", -180, 180, 45))
        else:
            st.caption("Drag to rotate. Pinch or use the chart toolbar to zoom.")
    if is_2d:
        factory = lambda: trig_plot(scale, frequency)
    elif is_projectile:
        factory = lambda: projectile_3d(speed, elevation, azimuth, interactive=not static)
    else:
        factory = lambda: surface(kind, scale, frequency, interactive=not static)
    try:
        render_figure(factory, key=f"visual::{kind}", camera=camera)
    except (ValueError, TypeError, ArithmeticError) as ex:
        st.error(f"Unable to generate plot: {ex}")

def learning_page():
    st.subheader("Learn by experimenting")
    st.markdown("""
- **Trigonometry:** Predict sin 30° and tan 45°, then check the results.
- **Algebra:** Solve x² − 7x + 12 = 0 and examine its graph.
- **Physics:** Compare a 20 m/s projectile at 30°, 45° and 60°.
- **Electricity:** Compare two resistors in series and parallel.
- **Visualization:** Change frequency and scale of a trigonometric surface.
    """)
    st.caption("Formulas are simplified high-school models. Use the stated assumptions and units.")
    with st.expander("About this project"):
        st.write("Python, NumPy, SymPy, Matplotlib, Plotly and native Streamlit.")
        st.write("The calculation engine is separate from the user interface so students can add formulas and tests.")
        st.write("No accounts, external APIs or database are required by the application.")

st.title("STEM Pocket Lab")
st.caption("Scientific calculator & visualizer")
mode = st.radio(
    "Choose a section", ["Calculate", "Visualize", "Learn"],
    horizontal=True, label_visibility="collapsed", key="main_mode",
)
if st.session_state.get("last_mode") != mode:
    st.session_state.pop("last_calculation", None)
    st.session_state["last_mode"] = mode
if mode == "Calculate":
    calculator_page()
elif mode == "Visualize":
    visualization_page()
else:
    learning_page()
st.caption("v1.0 · High school STEM")
