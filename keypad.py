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
[data-testid="stMainBlockContainer"] { padding-top: 4rem; padding-bottom: 2rem; }
.st-key-device {
    background: linear-gradient(160deg, #3b3f47 0%, #1d2025 100%);
    border: 1px solid #0d0f12;
    border-radius: 30px;
    padding: 0.8rem 0.7rem 0.8rem;
    box-shadow: 0 22px 50px rgba(0,0,0,.5), inset 0 1px 0 rgba(255,255,255,.14);
    max-width: 27rem;
    margin: 0 auto;
    flex: 0 0 auto !important;
    height: calc(100dvh - 7rem) !important;
    min-height: 28rem;
    display: flex !important; flex-direction: column !important; gap: 0.6rem !important; overflow: hidden;
}
/* Top half: the screen. Bottom half: keys that scroll on their own. */
.st-key-device [data-testid="stLayoutWrapper"]:has(> [class*="st-key-lcd"]) { flex: 0 0 auto; }
.st-key-device [data-testid="stLayoutWrapper"]:has(> .st-key-keys) {
    flex: 1 1 0; min-height: 0; overflow-y: auto; overscroll-behavior: contain;
    padding: 0.2rem 0.1rem 0.4rem; scrollbar-width: none;
}
.st-key-device [data-testid="stLayoutWrapper"]:has(> .st-key-keys)::-webkit-scrollbar { display: none; }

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
    background: #eef0f3;
    border-radius: 16px;
    padding: 0.7rem 0.8rem 0.5rem;
    box-shadow: inset 0 2px 6px rgba(0,0,0,.25);
}

.st-key-device [data-testid="stHorizontalBlock"] { flex-wrap: nowrap !important; gap: 0.4rem !important; }
.st-key-device [data-testid="stColumn"] { min-width: 0 !important; width: auto !important; flex: 1 1 0 !important; }
.st-key-device [data-testid="stVerticalBlock"] { gap: 0.45rem; }

/* Function-key group selector */
.st-key-deck { margin-top: 0.3rem; }
.st-key-deck label p { color: #cbd5e1; font-weight: 600; }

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
[class*="st-key-field-"] button {
    min-height: 2.4rem; height: auto; padding: 0.3rem 0.7rem; border-radius: 0.6rem;
    border: 1px solid #c3c9d2; background: #ffffff; color: #20232a; justify-content: flex-start;
}
[class*="st-key-field-"] button p { font-size: 0.9rem; text-align: left; }
[class*="st-key-field-on-"] button { border: 2px solid #0ea5e9; background: #e0f2fe; }
.lcd-bad { color: #fca5a5; text-shadow: none; font-size: 0.8rem !important; }
.st-key-panel [data-testid="stColumn"]:first-child { flex: 1 1 0 !important; }
.st-key-panel [data-testid="stColumn"]:last-child { flex: 0 0 3rem !important; }
</style>
"""
