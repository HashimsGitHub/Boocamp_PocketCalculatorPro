"""STEM Pocket Lab — mobile-first Streamlit application.

The UI uses native Streamlit components, without JavaScript, third-party UI
widgets or hidden/modified Streamlit controls. The only custom styling is the
CSS in keypad.py that gives the Calculator page its handheld-device look.

Gallery-first architecture: explore 16 curated examples in a card grid, tap to
open and modify, with live graph updates and no form-submit step.
"""
import html
from contextlib import nullcontext

import streamlit as st
import matplotlib.pyplot as plt

import keypad
import programs
from calculations import registry, calculate, fmt
from visualizations import (
    PLOT_LOCK, PLOT_OPTIONS, formula_plot, trig_plot, surface, projectile_3d,
)
from examples import EXAMPLES, examples_by_category, get_example

st.set_page_config(
    page_title="STEM Pocket Lab",
    page_icon="⚛️",
    layout="centered",
    initial_sidebar_state="collapsed",
)


SCREEN_BG = "#05070a"
SCREEN_STYLE = [
    "dark_background",
    {"figure.facecolor": SCREEN_BG, "axes.facecolor": SCREEN_BG, "savefig.facecolor": SCREEN_BG},
]


def render_figure(factory, key, camera=None, screen=False):
    """Render a native chart; close Matplotlib figures after display.

    ``screen=True`` draws a compact dark version for the calculator display.
    """
    with PLOT_LOCK:
        with plt.style.context(SCREEN_STYLE) if screen else nullcontext():
            fig = factory()
        if fig is None:
            return
        if isinstance(fig, plt.Figure):
            try:
                if camera is not None:
                    for ax in fig.axes:
                        if hasattr(ax, "view_init"):
                            ax.view_init(elev=camera[0], azim=camera[1])
                if screen:
                    fig.set_size_inches(fig.get_figwidth(), min(fig.get_figheight(), 3.4))
                st.pyplot(fig, width='stretch')
            finally:
                plt.close(fig)
        elif screen:
            fig.update_layout(
                template="plotly_dark", title=None, height=None,
                paper_bgcolor=SCREEN_BG, plot_bgcolor=SCREEN_BG,
                margin=dict(l=0, r=0, t=0, b=0), scene_bgcolor=SCREEN_BG,
                scene_camera=dict(eye=dict(x=1.6, y=1.6, z=0.9)),
            )
            fig.update_traces(showscale=False, selector=dict(type="surface"))
            st.plotly_chart(
                fig, width='stretch', height=250, key=key, theme=None,
                config={"responsive": True, "displaylogo": False},
            )
        else:
            st.plotly_chart(
                fig, width='stretch', height=380, key=key,
                config={"responsive": True, "displaylogo": False},
            )


def display_result(info):
    """Display the result of a calculation."""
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


def render_card_preview(example):
    """Render a small preview plot for an example card."""
    subject = example["subject"]
    formula_name = example["formula"]
    inputs = example["inputs"]
    try:
        info = calculate(subject, formula_name, **inputs)
        if info["plot"]:
            with PLOT_LOCK:
                fig = formula_plot(info)
                if fig and isinstance(fig, plt.Figure):
                    return fig
    except Exception:
        pass
    return None


def render_card_grid(examples):
    """Render a grid of calculator cards (responsive: 2 cols on desktop, 1 on mobile)."""
    cols = st.columns(2, gap="small")
    for i, example in enumerate(examples):
        col_idx = i % 2
        with cols[col_idx]:
            with st.container(border=True):
                st.markdown(f"**{example['title']}**")
                st.caption(example["subtitle"])
                
                # Render a small preview plot
                fig = render_card_preview(example)
                if fig:
                    st.pyplot(fig, width='stretch')
                    plt.close(fig)
                else:
                    st.caption("(No preview available)")
                
                # Open button
                if st.button(
                    "Open",
                    key=f"open_example::{example['id']}",
                    use_container_width=True,
                    type="primary",
                ):
                    st.session_state["open_calculator"] = example
                    st.rerun()


def home_page():
    """Gallery view: showcase calculators organized by category."""
    st.subheader("Pick a calculator")
    
    for category, examples_in_cat in examples_by_category():
        st.subheader(category, divider="blue")
        render_card_grid(examples_in_cat)


def open_calculator_page(example):
    """Live calculator view: pre-filled with an example, graph updates as you type."""
    if st.button("← Back to gallery", key="back_to_gallery"):
        st.session_state.pop("open_calculator", None)
        st.rerun()
    
    st.subheader(example["title"])
    st.caption(example["description"])
    
    subject = example["subject"]
    formula_name = example["formula"]
    spec = registry[subject][formula_name]
    
    # Show the formula
    st.markdown("**Formula**")
    st.write(spec["formula"])
    if spec["note"]:
        st.caption(spec["note"])
    
    # Live inputs: no form, no submit button
    st.markdown("**Adjust values**")
    values = {}
    for f in spec["fields"]:
        label = f["label"] + (f" ({f['unit']})" if f["unit"] else "")
        key = f"input::{subject}::{formula_name}::{f['key']}"
        
        # Use the example's pre-filled value if available, else use default
        default_value = example["inputs"].get(f["key"], f["default"])
        
        if f["kind"] == "text":
            values[f["key"]] = st.text_input(
                label, value=str(default_value), key=key
            )
        else:
            values[f["key"]] = st.number_input(
                label, value=float(default_value), format="%.10g", key=key
            )
    
    # Compute and display immediately (no submit step)
    try:
        info = calculate(subject, formula_name, **values)
        display_result(info)
        if info["plot"]:
            try:
                render_figure(lambda: formula_plot(info), key="formula_graph")
            except (ValueError, TypeError, ArithmeticError) as ex:
                st.warning(f"The calculation succeeded, but the graph could not be drawn: {ex}")
    except (ValueError, TypeError, ArithmeticError) as ex:
        st.error(f"Check your inputs: {ex}")


def old_calculator_page():
    """Legacy calculator page: subject/formula dropdowns with form submit.
    
    Available via 'Browse all' for users who prefer the full registry.
    """
    subject = st.selectbox("Subject", list(registry), key="calc_subject")
    name = st.selectbox(
        "Formula", list(registry[subject]), key=f"formula::{subject}",
    )
    spec = registry[subject][name]
    st.markdown("**Formula**")
    st.write(spec["formula"])
    if spec["note"]:
        st.caption(spec["note"])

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
            "Calculate", type="primary", use_container_width=True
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
    """Interactive visualization gallery."""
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


KEYPAD = [
    [("fn-sin", "sin", "sin("), ("fn-cos", "cos", "cos("), ("fn-tan", "tan", "tan("), ("fn-angle", None, None), ("clear", "AC", None)],
    [("fn-ln", "ln", "ln("), ("fn-log", "log", "log("), ("fn-sqrt", "√", "√("), ("fn-open", "(", "("), ("fn-close", ")", ")")],
    [("num-7", "7", "7"), ("num-8", "8", "8"), ("num-9", "9", "9"), ("fn-back", "⌫", None), ("op-div", "÷", "÷")],
    [("num-4", "4", "4"), ("num-5", "5", "5"), ("num-6", "6", "6"), ("fn-pi", "π", "π"), ("op-mul", "×", "×")],
    [("num-1", "1", "1"), ("num-2", "2", "2"), ("num-3", "3", "3"), ("fn-e", "e", "e"), ("op-sub", "−", "−")],
    [("num-0", "0", "0"), ("num-dot", ".", "."), ("op-pow", "^", "^"), ("fn-ans", "Ans", "Ans"), ("op-add", "\\+", "+")],
]


def press_key(name, token):
    """Keypad callback: update the calculator state before the page reruns."""
    state = st.session_state
    if name == "clear":
        state.update(calc_expr="", calc_result="", calc_error="")
    elif name == "fn-angle":
        state.calc_angle = "Rad" if state.calc_angle == "Deg" else "Deg"
    elif name == "fn-back":
        state.calc_expr = keypad.backspace(state.calc_expr)
        state.calc_result = state.calc_error = ""
    elif name == "equals":
        try:
            value = keypad.evaluate(state.calc_expr, state.calc_angle, state.calc_ans)
        except ValueError as ex:
            state.calc_error, state.calc_result = str(ex), ""
        else:
            state.calc_ans = value
            state.calc_result, state.calc_error = keypad.format_number(value), ""
    else:
        if state.calc_result and name.startswith("op-"):
            state.calc_expr = "Ans"
        elif state.calc_result:
            state.calc_expr = ""
        state.calc_expr += token
        state.calc_result = state.calc_error = ""


def open_program(program):
    st.session_state.calc_program = program


def close_program():
    st.session_state.calc_program = None
    st.session_state.calc_prog_value = None


def send_to_ans():
    """Feed the program's headline result into the keypad as Ans."""
    state = st.session_state
    if state.calc_prog_value is None:
        return
    state.calc_ans = state.calc_prog_value
    state.calc_expr = "Ans" if state.calc_result else state.calc_expr + "Ans"
    state.calc_result = state.calc_error = ""


def headline_value(result):
    values = result.values() if isinstance(result, dict) else [result]
    for value in values:
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            return float(value)
    return None


def run_program(program):
    """Draw the program's inputs in the current container; return what to show on screen."""
    if program["type"] == "formula":
        subject, name = program["subject"], program["formula"]
        spec = registry[subject][name]
        st.caption(spec["formula"] + (f" — {spec['note']}" if spec["note"] else ""))
        values = {}
        for f in spec["fields"]:
            label = f["label"] + (f" ({f['unit']})" if f["unit"] else "")
            key = f"prog::{name}::{f['key']}"
            if f["kind"] == "text":
                values[f["key"]] = st.text_input(label, value=str(f["default"]), key=key)
            else:
                values[f["key"]] = st.number_input(
                    label, value=float(f["default"]), format="%.10g", key=key)
        try:
            info = calculate(subject, name, **values)
        except (ValueError, TypeError, ArithmeticError) as ex:
            return {"status": name, "error": str(ex)}
        return {"status": f"{name}", "info": info,
                "factory": (lambda: formula_plot(info)) if info["plot"] else None}
    kind = program["kind"]
    prefix = f"prog::{kind}"
    if kind == "3D projectile":
        speed = st.slider("Launch speed (m/s)", 5, 50, 20, key=f"{prefix}::v")
        elevation = st.slider("Launch elevation (°)", 5, 85, 45, key=f"{prefix}::a")
        azimuth = st.slider("Launch azimuth (°)", 0, 360, 35, key=f"{prefix}::z")
        factory = lambda: projectile_3d(speed, elevation, azimuth)
        detail = f"{speed} m/s · {elevation}° · azimuth {azimuth}°"
    else:
        is_2d = kind == "Sine, cosine and tangent"
        scale = st.slider("Amplitude" if is_2d else "Scale", 0.2, 3.0, 1.0, 0.2, key=f"{prefix}::s")
        frequency = 1.0
        if kind in ("Sine, cosine and tangent", "Trigonometric surface", "Gaussian"):
            frequency = st.slider(
                "Shape parameter" if kind == "Gaussian" else "Frequency",
                0.5, 4.0, 1.0, 0.5, key=f"{prefix}::f")
        factory = (lambda: trig_plot(scale, frequency)) if is_2d else \
            (lambda: surface(kind, scale, frequency))
        detail = f"scale {scale:g}" + (f" · frequency {frequency:g}" if frequency != 1.0 else "")
    return {"status": kind, "detail": detail, "factory": factory, "visual": True}


def render_screen(state, view):
    """Calculator readout plus, when a program is open, its live visual."""
    expr = html.escape(state.calc_expr) or "0"
    if view is not None:
        shown = html.escape(state.calc_error or (f"= {state.calc_result}" if state.calc_result else ""))
        st.markdown(
            f'<div class="lcd compact"><span class="lcd-status">{state.calc_angle.upper()}</span>'
            f'<span class="lcd-expr">{expr}</span><span class="lcd-result">{shown}</span></div>',
            unsafe_allow_html=True,
        )
    else:
        if state.calc_error:
            bottom = f'<div class="lcd-line lcd-error">{html.escape(state.calc_error)}</div>'
        else:
            bottom = f'<div class="lcd-line lcd-result">{html.escape(state.calc_result)}</div>'
        st.markdown(
            f'<div class="lcd"><div class="lcd-status">{state.calc_angle.upper()}</div>'
            f'<div class="lcd-line lcd-expr">{expr}</div>{bottom}</div>',
            unsafe_allow_html=True,
        )
    if view is None:
        return
    readout = ""
    if "error" in view:
        readout = f'<div class="prog-error">{html.escape(view["error"])}</div>'
    elif "info" in view:
        info = view["info"]
        result = info["result"]
        if isinstance(result, dict):
            readout = " · ".join(
                f"{k.replace('_', ' ')} <b>{html.escape(fmt(v))}</b>"
                for k, v in list(result.items())[:4])
        else:
            readout = f"<b>{html.escape(fmt(result))}</b> {html.escape(info['unit'])}"
        readout += f'<div class="prog-sub">{html.escape(info["substituted"])}</div>'
    elif "detail" in view:
        readout = f'<span class="prog-sub">{html.escape(view["detail"])} · drag to rotate</span>'
    st.markdown(
        f'<div class="prog"><span class="prog-tag">{html.escape(view["status"])}</span>'
        f'<div class="prog-read">{readout}</div></div>',
        unsafe_allow_html=True,
    )
    if view.get("factory"):
        try:
            render_figure(view["factory"], key="screen_visual", screen=True)
        except (ValueError, TypeError, ArithmeticError) as ex:
            st.markdown(f'<div class="prog-error">Graph unavailable: {html.escape(str(ex))}</div>',
                        unsafe_allow_html=True)


def function_deck():
    """Math / physics / 3D keys that open a program on the screen."""
    tabs = st.tabs(["Math", "Physics", "3D"])
    groups = (
        ("math", programs.MATH_KEYS, "formula"),
        ("phys", programs.PHYSICS_KEYS, "formula"),
        ("viz", programs.VISUAL_KEYS, "visual"),
    )
    for tab, (group, keys, kind) in zip(tabs, groups):
        with tab:
            for start in range(0, len(keys), 4):
                row = keys[start:start + 4]
                for column, entry in zip(st.columns(4), row):
                    if kind == "formula":
                        key_id, label, subject, formula = entry
                        program = {"type": "formula", "subject": subject, "formula": formula}
                    else:
                        key_id, label, plot_kind = entry
                        program = {"type": "visual", "kind": plot_kind}
                    column.button(
                        label, key=f"prog-{group}-{key_id}", width="stretch",
                        on_click=open_program, args=(program,),
                    )


def calculator_page():
    """Handheld-style scientific calculator whose screen shows live math and 3D visuals."""
    state = st.session_state
    for key, default in (("calc_expr", ""), ("calc_result", ""), ("calc_error", ""),
                         ("calc_ans", 0.0), ("calc_angle", "Deg"),
                         ("calc_program", None), ("calc_prog_value", None)):
        state.setdefault(key, default)
    program = state.calc_program
    st.markdown(keypad.DEVICE_CSS, unsafe_allow_html=True)
    with st.container(key="device"):
        screen = st.container(key="lcd-prog" if program else "lcd")
        with st.container(key="keys"):
            panel = st.container(key="panel") if program else None
            for row in KEYPAD:
                for column, (name, label, token) in zip(st.columns(len(row)), row):
                    if name == "fn-angle":
                        label = state.calc_angle
                    column.button(
                        label, key=name, width="stretch",
                        on_click=press_key, args=(name, token),
                    )
            st.button("=", key="equals", width="stretch", on_click=press_key, args=("equals", None))
            function_deck()
    view = None
    if program:
        with panel:
            head, close = st.columns([5, 1])
            head.markdown(f"**{program.get('formula') or program['kind']}**")
            close.button("✕", key="close-prog", width="stretch", on_click=close_program)
            view = run_program(program)
            state.calc_prog_value = headline_value(view["info"]["result"]) if "info" in view else None
            if state.calc_prog_value is not None:
                st.button("Use result as Ans", key="ans-send", on_click=send_to_ans)
    with screen:
        render_screen(state, view)


def learning_page():
    """Learn by experimenting: tips and project info."""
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


# Main app layout
SECTIONS = ["Calculator", "Gallery", "Browse all", "Visualize", "Learn"]
mode = st.session_state.get("section", "Calculator")
last_mode = st.session_state.get("last_mode")

# Reset session state when mode changes
if last_mode != mode:
    st.session_state.pop("last_calculation", None)
    st.session_state.pop("open_calculator", None)
    st.session_state["last_mode"] = mode

if mode != "Calculator":
    st.title("STEM Pocket Lab")
    st.caption("Scientific calculator & visualizer")

# Route based on mode and open_calculator state
if st.session_state.get("open_calculator"):
    # Always show open_calculator view when active, regardless of mode
    example = st.session_state["open_calculator"]
    open_calculator_page(example)
elif mode == "Calculator":
    calculator_page()
elif mode == "Gallery":
    home_page()
elif mode == "Browse all":
    old_calculator_page()
elif mode == "Visualize":
    visualization_page()
else:  # Learn
    learning_page()

# Section switcher: tucked away so the home screen looks like a calculator
with st.expander("More sections", expanded=mode != "Calculator"):
    st.radio(
        "Choose a section",
        SECTIONS,
        index=SECTIONS.index(mode),
        horizontal=True,
        label_visibility="collapsed",
        key="section_picker",
        on_change=lambda: st.session_state.update(section=st.session_state.section_picker),
    )
