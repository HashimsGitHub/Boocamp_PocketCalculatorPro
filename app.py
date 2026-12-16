"""HoloCalc 3D — next-generation AI scientific calculator (Streamlit, mobile-first).

The UI uses native Streamlit components, without JavaScript, third-party UI
widgets or hidden/modified Streamlit controls. The only custom styling is the
CSS in keypad.py that gives the Calculator page its handheld-device look.

A handheld calculator: the keypad is the only input, and function keys open
live math, physics and 3D visuals on the screen at the top.
"""
import html
from contextlib import nullcontext

import streamlit as st
import matplotlib.pyplot as plt

import keypad
import programs
from calculations import registry, calculate, fmt
from visualizations import (
    PLOT_LOCK, formula_plot, trig_plot, surface, projectile_3d,
)

st.set_page_config(
    page_title="HoloCalc 3D · Next-Gen AI Scientific Calculator",
    page_icon="🧮",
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


APP_NAME = "HoloCalc 3D"
APP_TAGLINE = "Next-Gen AI Scientific"
APP_VERSION = "3.0"
BRAND_HTML = (
    f'<div class="brand"><span class="brand-name">{APP_NAME}</span>'
    f'<span class="brand-tag">{APP_TAGLINE}</span></div>'
)
FOOTER_HTML = (
    f'<div class="app-footer"><b>{APP_NAME}</b> v{APP_VERSION} · Math · Physics · 3D'
    '<br>Built with Python &amp; Streamlit for high-school STEM'
    '<br>No sign-in · no data stored'
    '<br><span>Simplified school models: check units and assumptions.</span></div>'
)

KEYPAD = [
    [("fn-sin", "sin", "sin("), ("fn-cos", "cos", "cos("), ("fn-tan", "tan", "tan("), ("fn-angle", None, None), ("clear", "AC", None)],
    [("fn-ln", "ln", "ln("), ("fn-log", "log", "log("), ("fn-sqrt", "√", "√("), ("op-pow", "^", "^"), ("fn-open", "(", "("), ("fn-close", ")", ")")],
    [("num-7", "7", "7"), ("num-8", "8", "8"), ("num-9", "9", "9"), ("fn-back", "⌫", None), ("op-div", "÷", "÷")],
    [("num-4", "4", "4"), ("num-5", "5", "5"), ("num-6", "6", "6"), ("fn-pi", "π", "π"), ("op-mul", "×", "×")],
    [("num-1", "1", "1"), ("num-2", "2", "2"), ("num-3", "3", "3"), ("fn-e", "e", "e"), ("op-sub", "−", "−")],
    [("num-0", "0", "0"), ("num-dot", ".", "."), ("num-comma", ",", ","), ("fn-ans", "Ans", "Ans"), ("op-add", "\\+", "+")],
]

# Visual programs take numbers from the keypad too: (key, label, default, min, max)
VISUAL_FIELDS = {
    "3D projectile": [("v", "Launch speed (m/s)", 20, 5, 50),
                      ("a", "Launch elevation (°)", 45, 5, 85),
                      ("z", "Launch azimuth (°)", 35, 0, 360)],
    "Sine, cosine and tangent": [("s", "Amplitude", 1, 0.2, 3), ("f", "Frequency", 1, 0.5, 4)],
    "Trigonometric surface": [("s", "Scale", 1, 0.2, 3), ("f", "Frequency", 1, 0.5, 4)],
    "Gaussian": [("s", "Scale", 1, 0.2, 3), ("f", "Shape parameter", 1, 0.5, 4)],
    "Ripple": [("s", "Scale", 1, 0.2, 3), ("f", "Wave frequency", 1, 0.5, 4)],
}
DEFAULT_VISUAL_FIELDS = [("s", "Scale", 1, 0.2, 3)]


def build_fields(program):
    """Fields the keypad fills in for a program, in Enter order."""
    if program["type"] == "formula":
        spec = registry[program["subject"]][program["formula"]]
        return [
            {"key": f["key"], "kind": f["kind"], "default": f["default"],
             "label": f["label"] + (f" ({f['unit']})" if f["unit"] else "")}
            for f in spec["fields"]
        ]
    fields = VISUAL_FIELDS.get(program["kind"], DEFAULT_VISUAL_FIELDS)
    return [{"key": k, "kind": "number", "label": label, "default": d, "min": lo, "max": hi}
            for k, label, d, lo, hi in fields]


def field_text(field, value):
    return value if field["kind"] == "text" else keypad.format_number(float(value))


def draft_value(state):
    """Value of a number field from what is being typed, or None if not yet valid."""
    try:
        return keypad.evaluate(state.calc_buffer, state.calc_angle, state.calc_ans)
    except ValueError:
        return None


def program_key(name, token):
    """Keypad input while a program is open: the keys fill in the selected field."""
    state = st.session_state
    field = state.calc_fields[state.calc_active]
    is_text = field["kind"] == "text"
    state.calc_error = ""
    if name == "clear":
        state.calc_buffer = ""
    elif name == "fn-back":
        if state.calc_buffer is None:
            state.calc_buffer = ""
        else:
            state.calc_buffer = (state.calc_buffer[:-1] if is_text
                                 else keypad.backspace(state.calc_buffer))
    elif name == "equals":
        commit_field(field, is_text)
    else:
        if is_text and not (name.startswith("num-") or name == "op-sub"):
            return
        text = "-" if is_text and token == "−" else token
        if state.calc_buffer is None:
            current = field_text(field, state.calc_values[field["key"]])
            state.calc_buffer = current + text if name.startswith("op-") and not is_text else text
        else:
            state.calc_buffer += text


def commit_field(field, is_text):
    """Enter: store the typed value and move to the next field."""
    state = st.session_state
    if state.calc_buffer is not None:
        if is_text:
            state.calc_values[field["key"]] = state.calc_buffer
        else:
            try:
                value = keypad.evaluate(state.calc_buffer, state.calc_angle, state.calc_ans)
            except ValueError as ex:
                state.calc_error = str(ex)
                return
            lo, hi = field.get("min"), field.get("max")
            if lo is not None and not lo <= value <= hi:
                state.calc_error = f"Enter a value from {lo:g} to {hi:g}."
                return
            state.calc_values[field["key"]] = value
        state.calc_buffer = None
    if state.calc_active + 1 < len(state.calc_fields):
        state.calc_active += 1
    else:
        keep_result_as_answer()


def keep_result_as_answer():
    """Last Enter: make the program's headline result available as Ans."""
    state = st.session_state
    value = state.calc_prog_value
    if value is not None:
        state.calc_ans = value
        state.calc_expr = state.calc_program.get("formula") or state.calc_program["kind"]
        state.calc_result, state.calc_error = keypad.format_number(value), ""


def press_key(name, token):
    """Keypad callback: update the calculator state before the page reruns."""
    state = st.session_state
    if name == "fn-angle":
        state.calc_angle = "Rad" if state.calc_angle == "Deg" else "Deg"
        return
    if state.calc_program:
        program_key(name, token)
        return
    if name == "num-comma":
        return
    if name == "clear":
        state.update(calc_expr="", calc_result="", calc_error="")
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
    state = st.session_state
    fields = build_fields(program)
    state.update(
        calc_program=program, calc_fields=fields, calc_active=0, calc_buffer=None,
        calc_values={f["key"]: f["default"] for f in fields},
        calc_error="", calc_prog_value=None,
    )


def close_program():
    st.session_state.update(calc_program=None, calc_prog_value=None, calc_buffer=None, calc_error="")


def select_field(index):
    st.session_state.update(calc_active=index, calc_buffer=None, calc_error="")


def headline_value(result):
    values = result.values() if isinstance(result, dict) else [result]
    for value in values:
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            return float(value)
    return None


def program_values(state):
    """Committed values, with the field being typed shown live once it parses."""
    values = dict(state.calc_values)
    field = state.calc_fields[state.calc_active]
    if state.calc_buffer is not None:
        if field["kind"] == "text":
            values[field["key"]] = state.calc_buffer
        else:
            draft = draft_value(state)
            lo, hi = field.get("min"), field.get("max")
            if draft is not None and (lo is None or lo <= draft <= hi):
                values[field["key"]] = draft
    return values


def run_program(program, state):
    """Compute the program from the keypad-entered fields; return what to show on screen."""
    values = program_values(state)
    if program["type"] == "formula":
        subject, name = program["subject"], program["formula"]
        args = {f["key"]: values[f["key"]] if f["kind"] == "text" else float(values[f["key"]])
                for f in state.calc_fields}
        try:
            info = calculate(subject, name, **args)
        except (ValueError, TypeError, ArithmeticError) as ex:
            return {"status": name, "error": str(ex)}
        return {"status": name, "info": info,
                "factory": (lambda: formula_plot(info)) if info["plot"] else None}
    kind = program["kind"]
    v = {k: float(x) for k, x in values.items()}
    if kind == "3D projectile":
        factory = lambda: projectile_3d(v["v"], v["a"], v["z"])
        detail = f"{v['v']:g} m/s · {v['a']:g}° · azimuth {v['z']:g}°"
    elif kind == "Sine, cosine and tangent":
        factory = lambda: trig_plot(v["s"], v["f"])
        detail = f"amplitude {v['s']:g} · frequency {v['f']:g}"
    else:
        factory = lambda: surface(kind, v["s"], v.get("f", 1.0))
        detail = f"scale {v['s']:g}" + (f" · parameter {v['f']:g}" if "f" in v else "")
    return {"status": kind, "detail": detail, "factory": factory, "visual": True}


def program_panel(state):
    """Field tiles: tap one to select it, then type on the keypad and press =."""
    program = state.calc_program
    head, close = st.columns([5, 1])
    head.markdown(f"**{program.get('formula') or program['kind']}**")
    close.button("✕", key="close-prog", width="stretch", on_click=close_program)
    if program["type"] == "formula":
        spec = registry[program["subject"]][program["formula"]]
        st.caption(spec["formula"] + (f" — {spec['note']}" if spec["note"] else ""))
    st.caption("Type with the keypad · press = to confirm and move on")
    for i, field in enumerate(state.calc_fields):
        active = i == state.calc_active
        shown = state.calc_buffer if active and state.calc_buffer is not None \
            else field_text(field, state.calc_values[field["key"]])
        st.button(
            f"{field['label']}: {shown}{'▌' if active else ''}",
            key=f"field-{'on' if active else 'off'}-{i}", width="stretch",
            on_click=select_field, args=(i,),
        )


def render_screen(state, view):
    """Calculator readout plus, when a program is open, its live visual."""
    if view is None:
        expr = html.escape(state.calc_expr) or "0"
        if state.calc_error:
            bottom = f'<div class="lcd-line lcd-error">{html.escape(state.calc_error)}</div>'
        else:
            bottom = f'<div class="lcd-line lcd-result">{html.escape(state.calc_result)}</div>'
        st.markdown(
            f'<div class="lcd"><div class="lcd-status">{state.calc_angle.upper()}</div>'
            f'<div class="lcd-line lcd-expr">{expr}</div>{bottom}</div>',
            unsafe_allow_html=True,
        )
        return
    field = state.calc_fields[state.calc_active]
    typed = state.calc_buffer if state.calc_buffer is not None \
        else field_text(field, state.calc_values[field["key"]])
    entry = html.escape(state.calc_error) if state.calc_error else html.escape(typed) + "▌"
    entry_class = "lcd-result lcd-bad" if state.calc_error else "lcd-result"
    st.markdown(
        f'<div class="lcd compact"><span class="lcd-status">{state.calc_angle.upper()}</span>'
        f'<span class="lcd-expr">{html.escape(field["label"])}</span>'
        f'<span class="{entry_class}">{entry}</span></div>',
        unsafe_allow_html=True,
    )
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
    groups = {
        "Math": ("math", programs.MATH_KEYS, "formula"),
        "Physics": ("phys", programs.PHYSICS_KEYS, "formula"),
        "3D": ("viz", programs.VISUAL_KEYS, "visual"),
    }
    choice = st.radio(
        "Function keys", list(groups), horizontal=True, key="deck",
        label_visibility="collapsed",
    )
    group, keys, kind = groups[choice]
    for start in range(0, len(keys), 4):
        for column, entry in zip(st.columns(4), keys[start:start + 4]):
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
                         ("calc_ans", 0.0), ("calc_angle", "Deg"), ("calc_program", None),
                         ("calc_prog_value", None), ("calc_buffer", None)):
        state.setdefault(key, default)
    program = state.calc_program
    st.markdown(keypad.DEVICE_CSS, unsafe_allow_html=True)
    with st.container(key="device"):
        st.markdown(BRAND_HTML, unsafe_allow_html=True)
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
            with st.container(key="deck-panel"):
                function_deck()
    view = None
    if program:
        view = run_program(program, state)
        state.calc_prog_value = headline_value(view["info"]["result"]) if "info" in view else None
        with panel:
            program_panel(state)
    with screen:
        render_screen(state, view)
    st.markdown(FOOTER_HTML, unsafe_allow_html=True)


calculator_page()
