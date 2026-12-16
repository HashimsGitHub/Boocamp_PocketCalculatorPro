# Extend the AI Calculator with your coding agent

This guide is for students who want to add features to the STEM Pocket Lab calculator using an AI coding agent (GitHub Copilot, Claude, ChatGPT and similar). Paste the prompts below into your agent, review what it changes, run the tests and push.

## How the app fits together

| File | What it does | Change it when you want to… |
|------|--------------|------------------------------|
| [app.py](app.py) | Draws the calculator: screen, keypad, input tiles and function keys | change layout or behaviour |
| [programs.py](programs.py) | Lists the Math, Physics and 3D function keys | add, remove or rename a key |
| [calculations.py](calculations.py) | All formulas (`registry`) and their inputs | add a new formula |
| [visualizations.py](visualizations.py) | 2D graphs (Matplotlib) and 3D surfaces (Plotly) | add a graph or 3D shape |
| [keypad.py](keypad.py) | Safe expression evaluator and all CSS styling | change the look, colours or keypad maths |
| [tests/](tests) | Automated checks | prove your change works |

Function keys open a **program** on the screen. Its inputs are typed on the keypad and confirmed with `=`.

## Ground rules (include these in your prompt)

- Use native Streamlit widgets only. No JavaScript and no third-party UI components.
- Keep all custom CSS in `DEVICE_CSS` in `keypad.py`, and target widgets through `st-key-<key>` classes.
- All input must come from the keypad. Don't add `st.text_input` or `st.number_input`.
- Never use Python's `eval`. Use the evaluator in `keypad.py`.
- Add a test for every new feature, and keep `python -m unittest discover -s tests` passing.

## Recipes

### 1. Add a new 3D shape

> Add a new 3D surface called "Wave interference" to `surface()` in visualizations.py, computing `Z = scale*(sin(frequency*X) + sin(frequency*Y))`. Add it to `PLOT_OPTIONS`, add a key `("wavei", "Interf", "Wave interference")` to `VISUAL_KEYS` in programs.py, and give it Scale and Frequency inputs in `VISUAL_FIELDS` in app.py. Make sure tests pass.

### 2. Add a new physics or math formula with a graph

> Add a "Free fall" formula to the "Motion and mechanics" section of calculations.py, with inputs height (m) and g (m/s², default 9.81), returning fall time and impact speed. Give it a graph of height against time in `formula_plot()`. Add a Physics key for it in programs.py. Add a known-answer check in tests/test_calculations.py: from 20 m the time is about 2.019 s.

New formulas use the `add(name, formula, expr, fields, fun, unit, note, plot)` helper in `calculations.py`. Inputs are made with `F(key, label, unit, default)`.

### 3. Add a keypad key

> Add an `x²` key to the keypad in app.py that types `^2`, and a `1/x` key. Keep the keypad rows tidy and add tests in tests/test_keypad.py.

To add a new maths function (for example `abs(`), update `TOKEN_RE`, `FUNCTION_TOKENS` and the `functions` dictionary in `evaluate()` in `keypad.py`.

### 4. Restyle the calculator

> Change the 3D function keys in keypad.py from magenta to a green "matrix" glow, and give the display a subtle scan-line effect. CSS only, inside DEVICE_CSS.

Each key group's colour is set by `--glow` (an RGB triple) in `keypad.py`.

### 5. Ideas for bigger features

- **History:** a list of the last 10 calculations on the screen. Store it in `st.session_state`.
- **Memory keys:** `M+`, `M−` and `MR` that store a value between calculations.
- **Unit converter programs:** for example km/h ↔ m/s, °C ↔ °F, with a graph.
- **Animated 3D:** use a Plotly animation frame to show a projectile flying.
- **Challenge mode:** the screen asks a question ("What is sin 30°?") and checks the student's keypad answer.

## Check your work

```bash
python -m unittest discover -s tests -v   # all tests must pass
python -m streamlit run app.py            # try it at http://localhost:8501
```

Test on a phone-sized window (about 390 px wide) in your browser's developer tools, and check that text is readable. Then commit and push to `main`; Streamlit Community Cloud redeploys automatically.

## Tips for prompting your agent

- Name the exact file and function you want changed.
- Ask for one feature at a time, and run the tests after each.
- Ask the agent to explain the change before you accept it, so you learn how it works.
- If something breaks, paste the full error message back to the agent.
