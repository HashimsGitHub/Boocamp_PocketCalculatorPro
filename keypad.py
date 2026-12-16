"""Handheld-calculator engine and device styling for the Calculator page.

The expression evaluator is separate from the UI so it can be tested without
Streamlit. Only arithmetic, a few functions and constants are allowed: input is
parsed with ``ast`` and never passed to ``eval``.
"""
import ast
import math
import re

TOKEN_RE = re.compile(
    r"\d+\.?\d*|\.\d+|sin\(|cos\(|tan\(|ln\(|log\(|√\(|π|e|Ans|[+\-−×÷^()]"
)
FUNCTION_TOKENS = {"sin(", "cos(", "tan(", "ln(", "log(", "√("}
VALUE_TOKENS = {"π", "e", "Ans"}
OPERATOR_TOKENS = {"+", "-", "−", "×", "÷", "^"}
MAX_EXPONENT = 1000


def tokenize(text):
    return TOKEN_RE.findall(text)


def _is_number(token):
    return token[0].isdigit() or token[0] == "."


def _ends_value(token):
    return _is_number(token) or token in VALUE_TOKENS or token == ")"


def _starts_value(token):
    return _is_number(token) or token in VALUE_TOKENS or token == "(" or token in FUNCTION_TOKENS


def to_python(text):
    """Convert calculator tokens to a Python expression string."""
    tokens = tokenize(text)
    if "".join(tokens) != re.sub(r"\s+", "", text):
        raise ValueError("Unsupported character in expression.")
    if not tokens:
        raise ValueError("Enter an expression first.")
    out, previous, depth = [], None, 0
    for token in tokens:
        if previous is not None and _ends_value(previous) and _starts_value(token):
            out.append("*")
        if token in FUNCTION_TOKENS:
            name = {"√(": "sqrt("}.get(token, token)
            out.append(name)
            depth += 1
        elif token == "(":
            out.append(token)
            depth += 1
        elif token == ")":
            if depth == 0:
                raise ValueError("Unmatched closing bracket.")
            out.append(token)
            depth -= 1
        elif token == "π":
            out.append("pi")
        elif token == "Ans":
            out.append("ans")
        else:
            out.append({"×": "*", "÷": "/", "−": "-", "^": "**"}.get(token, token))
        previous = token
    return "".join(out) + ")" * depth


def evaluate(text, angle="Deg", ans=0.0):
    """Evaluate a calculator expression and return a float."""
    degrees = angle == "Deg"
    functions = {
        "sin": lambda x: math.sin(math.radians(x) if degrees else x),
        "cos": lambda x: math.cos(math.radians(x) if degrees else x),
        "tan": lambda x: _tan(x, degrees),
        "ln": _positive(math.log),
        "log": _positive(math.log10),
        "sqrt": _sqrt,
    }
    names = {"pi": math.pi, "e": math.e, "ans": float(ans)}
    try:
        tree = ast.parse(to_python(text), mode="eval")
    except SyntaxError:
        raise ValueError("Syntax error.") from None
    try:
        value = _eval(tree.body, functions, names)
    except ZeroDivisionError:
        raise ValueError("Cannot divide by zero.") from None
    except OverflowError:
        raise ValueError("Result is too large.") from None
    if isinstance(value, complex) or math.isnan(value) or math.isinf(value):
        raise ValueError("Result is not a real number.")
    return value


def _positive(function):
    def wrapped(x):
        if x <= 0:
            raise ValueError("Logarithm needs a positive value.")
        return function(x)
    return wrapped


def _sqrt(x):
    if x < 0:
        raise ValueError("Square root needs a non-negative value.")
    return math.sqrt(x)


def _tan(x, degrees):
    radians = math.radians(x) if degrees else x
    if abs(math.cos(radians)) < 1e-12:
        raise ValueError("tan is undefined here.")
    return math.tan(radians)


def _eval(node, functions, names):
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return float(node.value)
    if isinstance(node, ast.Name) and node.id in names:
        return names[node.id]
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
        value = _eval(node.operand, functions, names)
        return -value if isinstance(node.op, ast.USub) else value
    if isinstance(node, ast.BinOp):
        left = _eval(node.left, functions, names)
        right = _eval(node.right, functions, names)
        if isinstance(node.op, ast.Add):
            return left + right
        if isinstance(node.op, ast.Sub):
            return left - right
        if isinstance(node.op, ast.Mult):
            return left * right
        if isinstance(node.op, ast.Div):
            return left / right
        if isinstance(node.op, ast.Pow):
            if abs(right) > MAX_EXPONENT:
                raise ValueError("Exponent is too large.")
            return left ** right
    if (
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id in functions
        and len(node.args) == 1
        and not node.keywords
    ):
        return functions[node.func.id](_eval(node.args[0], functions, names))
    raise ValueError("Unsupported expression.")


def backspace(text):
    """Remove the last token (a whole function name such as ``sin(``)."""
    tokens = tokenize(text)
    if not tokens:
        return ""
    last = tokens[-1][:-1] if _is_number(tokens[-1]) else ""
    return "".join(tokens[:-1]) + last


def format_number(value):
    if value == int(value) and abs(value) < 1e12:
        return str(int(value))
    return f"{value:.10g}"


# Device styling: targets native widgets through Streamlit's st-key-<key> classes.
DEVICE_CSS = """
<style>
html, body, .stApp, [data-testid="stHeader"] { background: #000000 !important; color-scheme: dark; }
[data-testid="stMainBlockContainer"] { padding-top: 4rem; padding-bottom: 2rem; }
.st-key-device {
    background: linear-gradient(160deg, #3b3f47 0%, #1d2025 100%);
    border: 1px solid #0d0f12;
    border-radius: 30px;
    padding: 0.8rem 0.7rem 0.8rem;
    box-shadow: 0 22px 50px rgba(0,0,0,.5), inset 0 1px 0 rgba(255,255,255,.14);
    max-width: 27rem;
    margin: 0 auto;
    gap: 0.6rem !important;
}
/* Normal page flow: the screen sits above the keys and the whole page scrolls. */

/* Brand plate above the screen, like a real calculator */
.brand { display: flex; align-items: baseline; justify-content: space-between; gap: 0.5rem; padding: 0.1rem 0.35rem 0.45rem; white-space: nowrap; line-height: 1.2; }
.brand-name {
    font: 800 1.05rem ui-monospace, Menlo, Consolas, monospace; letter-spacing: .08em;
    background: linear-gradient(90deg, #67e8f9, #a78bfa 55%, #f472b6);
    -webkit-background-clip: text; background-clip: text; color: transparent;
    filter: drop-shadow(0 0 6px rgba(125,211,252,.45));
}
.brand-tag { font: 600 0.58rem ui-monospace, Menlo, Consolas, monospace; letter-spacing: .16em; text-transform: uppercase; color: #94a3b8; overflow: hidden; text-overflow: ellipsis; }

/* Footer under the device */
.app-footer {
    max-width: 27rem; margin: 1rem auto 0; text-align: center; line-height: 1.6;
    font: 0.72rem ui-monospace, Menlo, Consolas, monospace; color: #94a3b8;
}
.app-footer b { color: #7dd3fc; }
.app-footer span { color: #64748b; }

/* The screen: a dark, glossy display with a bezel */
[class*="st-key-lcd"] {
    background: radial-gradient(120% 90% at 20% 0%, #101a26 0%, #05070a 60%);
    border: 3px solid #0b0c0f;
    border-radius: 18px;
    padding: 0.5rem 0.7rem 0.5rem;
    gap: 0.3rem;
    box-shadow: inset 0 0 22px rgba(0,180,255,.12), inset 0 2px 8px rgba(0,0,0,.8), 0 0 0 1px #3a3f48;
    overflow: hidden;
}
.st-key-lcd-prog { height: 45dvh; min-height: 15rem; }
.lcd { color: #e8f7ff; font-family: ui-monospace, "SFMono-Regular", Menlo, Consolas, monospace; }
.lcd.compact { display: flex; gap: 0.6rem; align-items: baseline; white-space: nowrap; overflow: hidden; }
.lcd.compact .lcd-expr { flex: 1; text-align: right; font-size: 0.95rem; min-height: 0; overflow: hidden; }
.lcd.compact .lcd-result { font-size: 1.05rem; min-height: 0; }
.lcd-status { font-size: 0.68rem; letter-spacing: .12em; color: #38bdf8; opacity: .85; }
.lcd-line { display: flex; justify-content: flex-end; overflow: hidden; white-space: nowrap; }
.lcd-expr { font-size: 1.05rem; min-height: 1.4rem; color: #9fb4c4; }
.lcd-result { font-size: 1.9rem; font-weight: 700; min-height: 2.3rem; text-shadow: 0 0 14px rgba(56,189,248,.6); }
.lcd-error { font-size: 0.9rem; font-weight: 700; min-height: 2.3rem; white-space: normal; text-align: right; color: #fca5a5; }
.prog { color: #e8f7ff; font-family: ui-monospace, Menlo, Consolas, monospace; border-top: 1px solid rgba(56,189,248,.25); padding-top: 0.3rem; }
.prog-tag { font-size: 0.66rem; letter-spacing: .1em; text-transform: uppercase; color: #a78bfa; }
.prog-read { font-size: 0.78rem; line-height: 1.3; }
.prog-read b { color: #5eead4; text-shadow: 0 0 10px rgba(94,234,212,.5); }
.prog-sub { font-size: 0.68rem; color: #8aa0b2; }
.prog-error { font-size: 0.8rem; color: #fca5a5; }
[class*="st-key-lcd"] [data-testid="stMarkdownContainer"] { margin-bottom: 0 !important; }
[class*="st-key-lcd"] [data-testid="stMarkdownContainer"] p { margin: 0; }
[class*="st-key-lcd"] [data-testid="stElementContainer"] { margin: 0; }
/* Visuals fill what is left of the screen */
.st-key-lcd-prog [data-testid="stPlotlyChart"] { height: calc(45dvh - 9.5rem) !important; min-height: 8rem; }
.st-key-lcd-prog [data-testid="stImage"] { text-align: center; }
.st-key-lcd-prog [data-testid="stImage"] img { max-height: calc(45dvh - 9.5rem); width: auto !important; max-width: 100%; object-fit: contain; }

/* Program panel: inputs for the open function */
.st-key-panel {
    background: #101317;
    border: 1px solid #2a2f37;
    border-radius: 16px;
    padding: 0.7rem 0.8rem 0.5rem;
    box-shadow: inset 0 2px 6px rgba(0,0,0,.25);
}

.st-key-device [data-testid="stHorizontalBlock"] { flex-wrap: nowrap !important; gap: 0.4rem !important; }
.st-key-device [data-testid="stColumn"] { min-width: 0 !important; width: auto !important; flex: 1 1 0 !important; }
.st-key-device [data-testid="stVerticalBlock"] { gap: 0.45rem; }

/* Function deck: a dark holographic panel with a faint circuit grid */
.st-key-deck-panel {
    margin-top: 0.5rem; padding: 0.75rem 0.6rem 0.8rem; border-radius: 18px;
    background:
        radial-gradient(120% 70% at 50% 0%, rgba(56,189,248,.16) 0%, rgba(0,0,0,0) 60%),
        linear-gradient(rgba(56,189,248,.07) 1px, transparent 1px) 0 0 / 18px 18px,
        linear-gradient(90deg, rgba(56,189,248,.07) 1px, transparent 1px) 0 0 / 18px 18px,
        #05080d;
    border: 1px solid rgba(56,189,248,.28);
    box-shadow: inset 0 0 24px rgba(56,189,248,.12), 0 0 18px rgba(56,189,248,.10);
}

/* Group switch: segmented neon pill instead of radio dots */
.st-key-deck, .st-key-deck [data-testid="stRadio"], .st-key-deck [data-testid="stRadio"] > div { width: 100% !important; }
.st-key-deck [role="radiogroup"] {
    display: flex; flex-wrap: nowrap; gap: 0.3rem; width: 100%;
    padding: 0.25rem; border-radius: 999px;
    background: rgba(15,23,42,.85); border: 1px solid rgba(148,163,184,.25);
}
.st-key-deck [role="radiogroup"] > label {
    flex: 1 1 0; justify-content: center; margin: 0 !important; padding: 0.35rem 0;
    border-radius: 999px; cursor: pointer; transition: background .15s, box-shadow .15s;
}
.st-key-deck [role="radiogroup"] > label > div:first-child { display: none; }
.st-key-deck [role="radiogroup"] > label > div:last-child { padding: 0; margin: 0; }
.st-key-deck [role="radiogroup"] > label p {
    color: #94a3b8; font: 600 0.78rem ui-monospace, Menlo, Consolas, monospace;
    letter-spacing: .14em; text-transform: uppercase; margin: 0; white-space: nowrap;
}
.st-key-deck [role="radiogroup"] > label:has(input:checked) {
    background: linear-gradient(90deg, rgba(34,211,238,.25), rgba(168,85,247,.25));
    box-shadow: inset 0 0 0 1px rgba(125,211,252,.7), 0 0 14px rgba(56,189,248,.45);
}
.st-key-deck [role="radiogroup"] > label:has(input:checked) p {
    color: #e0f7ff; text-shadow: 0 0 8px rgba(125,211,252,.9);
}

/* Keycaps (scoped so number-input steppers etc. are untouched) */
:is([class*="st-key-num-"], [class*="st-key-op-"], [class*="st-key-fn-"], [class*="st-key-prog-"],
    .st-key-clear, .st-key-equals, .st-key-close-prog) button {
    height: 3.1rem; width: 100%; padding: 0; border: none; border-radius: 0.7rem;
    font-weight: 600; transition: transform .04s, box-shadow .04s;
    box-shadow: 0 4px 0 var(--cap-edge), 0 6px 8px rgba(0,0,0,.4), inset 0 1px 0 rgba(255,255,255,.35);
    background: var(--cap); color: var(--cap-text);
}
:is([class*="st-key-num-"], [class*="st-key-op-"], [class*="st-key-fn-"], [class*="st-key-prog-"],
    .st-key-clear, .st-key-equals, .st-key-close-prog) button p {
    color: var(--cap-text); font-size: 1rem; margin: 0; white-space: nowrap;
}
:is([class*="st-key-num-"], [class*="st-key-op-"], [class*="st-key-fn-"], [class*="st-key-prog-"],
    .st-key-clear, .st-key-equals, .st-key-close-prog) button:is(:hover, :focus:not(:active), :focus-visible) {
    border: none; color: var(--cap-text); background: var(--cap); outline: none;
}
:is([class*="st-key-num-"], [class*="st-key-op-"], [class*="st-key-fn-"], [class*="st-key-prog-"],
    .st-key-clear, .st-key-equals, .st-key-close-prog) button:hover { filter: brightness(1.08); }
:is([class*="st-key-num-"], [class*="st-key-op-"], [class*="st-key-fn-"], [class*="st-key-prog-"],
    .st-key-clear, .st-key-equals, .st-key-close-prog) button:active {
    transform: translateY(3px); box-shadow: 0 1px 0 var(--cap-edge), inset 0 2px 5px rgba(0,0,0,.35);
    background: var(--cap); color: var(--cap-text); border: none;
}

[class*="st-key-num-"] { --cap: #eceef1; --cap-edge: #9aa0a8; --cap-text: #20232a; }
[class*="st-key-op-"]  { --cap: #f59e0b; --cap-edge: #a66a05; --cap-text: #ffffff; }
[class*="st-key-fn-"]  { --cap: #6b7280; --cap-edge: #3f444d; --cap-text: #ffffff; }
.st-key-clear          { --cap: #ef4444; --cap-edge: #991b1b; --cap-text: #ffffff; }
.st-key-equals         { --cap: #22c55e; --cap-edge: #15803d; --cap-text: #ffffff; }
.st-key-close-prog     { --cap: #ef4444; --cap-edge: #991b1b; --cap-text: #ffffff; }
[class*="st-key-prog-math-"] { --cap: #3b82f6; --cap-edge: #1d4ed8; --cap-text: #ffffff; }
[class*="st-key-prog-phys-"] { --cap: #8b5cf6; --cap-edge: #5b21b6; --cap-text: #ffffff; }
[class*="st-key-prog-viz-"]  { --cap: #ec4899; --cap-edge: #9d174d; --cap-text: #ffffff; }
.st-key-close-prog button { height: 2rem; border-radius: 0.5rem; }

/* Function keys: neon glass instead of plastic keycaps */
[class*="st-key-prog-math-"] { --glow: 34, 211, 238;  --ink: 207, 250, 254; }
[class*="st-key-prog-phys-"] { --glow: 168, 85, 247;  --ink: 237, 233, 254; }
[class*="st-key-prog-viz-"]  { --glow: 244, 63, 194;  --ink: 253, 232, 247; }
.st-key-deck-panel [class*="st-key-prog-"] button {
    position: relative; overflow: hidden; height: 2.9rem; border-radius: 0.75rem;
    background:
        linear-gradient(160deg, rgba(var(--glow), .22) 0%, rgba(var(--glow), .04) 45%, rgba(2,6,12,.92) 100%);
    border: 1px solid rgba(var(--glow), .6);
    box-shadow: 0 0 10px rgba(var(--glow), .30), inset 0 0 12px rgba(var(--glow), .14),
                inset 0 1px 0 rgba(255,255,255,.12);
    transition: transform .08s, box-shadow .15s, border-color .15s;
}
.st-key-deck-panel [class*="st-key-prog-"] button::before {
    content: ""; position: absolute; left: 12%; right: 12%; top: 0; height: 1px;
    background: linear-gradient(90deg, transparent, rgba(var(--glow), 1), transparent);
}
.st-key-deck-panel [class*="st-key-prog-"] button::after {
    content: ""; position: absolute; top: 0; bottom: 0; width: 40%; left: -60%;
    background: linear-gradient(100deg, transparent, rgba(255,255,255,.18), transparent);
    transform: skewX(-20deg); transition: left .45s ease;
}
.st-key-deck-panel [class*="st-key-prog-"] button p {
    color: rgb(var(--ink)); font: 600 0.86rem ui-monospace, Menlo, Consolas, monospace;
    letter-spacing: .03em; text-shadow: 0 0 6px rgba(var(--glow), .9), 0 0 14px rgba(var(--glow), .5);
}
.st-key-deck-panel [class*="st-key-prog-"] button:is(:hover, :focus:not(:active), :focus-visible) {
    background:
        linear-gradient(160deg, rgba(var(--glow), .30) 0%, rgba(var(--glow), .06) 45%, rgba(2,6,12,.92) 100%);
    border: 1px solid rgba(var(--glow), .9); filter: none;
    box-shadow: 0 0 16px rgba(var(--glow), .55), inset 0 0 14px rgba(var(--glow), .22);
}
.st-key-deck-panel [class*="st-key-prog-"] button:hover::after { left: 120%; }
.st-key-deck-panel [class*="st-key-prog-"] button:active {
    transform: scale(.96);
    background: rgba(var(--glow), .35); border: 1px solid rgba(var(--glow), 1);
    box-shadow: 0 0 22px rgba(var(--glow), .8), inset 0 0 18px rgba(var(--glow), .45);
}
[class*="st-key-field-"] button {
    min-height: 2.4rem; height: auto; padding: 0.3rem 0.7rem; border-radius: 0.6rem;
    border: 1px solid #334155; background: #1e232b; color: #f1f5f9; justify-content: flex-start;
}
[class*="st-key-field-"] button:is(:hover, :focus, :active) { background: #1e232b; color: #f1f5f9; border-color: #475569; }
[class*="st-key-field-"] button p { font-size: 0.9rem; text-align: left; color: #f1f5f9; }
[class*="st-key-field-on-"] button, [class*="st-key-field-on-"] button:is(:hover, :focus, :active) {
    border: 2px solid #38bdf8; background: #0c2a3d;
}
.lcd-bad { color: #fca5a5; text-shadow: none; font-size: 0.8rem !important; }
.st-key-panel, .st-key-panel p, .st-key-panel strong { color: #f1f5f9; }
.st-key-panel [data-testid="stCaptionContainer"], .st-key-panel [data-testid="stCaptionContainer"] p { color: #94a3b8; }
.st-key-panel [data-testid="stColumn"]:first-child { flex: 1 1 0 !important; }
.st-key-panel [data-testid="stColumn"]:last-child { flex: 0 0 3rem !important; }
</style>
"""
