# SKILLS.md: guide for AI coding agents

Read this before changing HoloCalc 3D. It covers the architecture, the rules you must not break, step-by-step recipes and the checks to run before you finish. For student-friendly ready-to-paste prompts, see [EXTENDING.md](EXTENDING.md).

## 1. What the app is

HoloCalc 3D is a single-page Streamlit app that looks and behaves like a handheld scientific calculator on a phone.

- **Top:** a dark "holographic" display showing the expression, results, 2D graphs and interactive 3D Plotly plots.
- **Bottom:** a classic keypad, then a neon function deck with three groups: Math, Physics and 3D.
- **Input:** every value is typed on the keypad. `=` confirms the current input (Enter) and moves to the next one.

Stack: Python 3.12, `streamlit==1.52.0`, `numpy`, `sympy`, `matplotlib`, `plotly` (pinned in [requirements.txt](requirements.txt)).

## 2. Hard rules

1. **Native Streamlit widgets only.** No JavaScript, no `components.html`, no third-party UI packages.
2. **All CSS lives in `DEVICE_CSS` in [keypad.py](keypad.py).** Target widgets through Streamlit's `st-key-<key>` classes. Inject it once with `st.markdown(..., unsafe_allow_html=True)`.
3. **The keypad is the only input.** Never add `st.text_input`, `st.number_input` or `st.slider` to the calculator. The tests check for this.
4. **Never use `eval`/`exec`.** Expressions go through `keypad.evaluate()`, an `ast`-based whitelist evaluator.
5. **Escape user-visible text** with `html.escape()` before putting it in `st.markdown` HTML.
6. **Readable in any phone mode.** The theme is forced dark in [.streamlit/config.toml](.streamlit/config.toml). New colours must have good contrast on near-black.
7. **Keep tests green:** `python -m unittest discover -s tests`.

## 3. File map

| File | Responsibility |
|------|----------------|
| [app.py](app.py) | Page setup, brand and footer, keypad layout (`KEYPAD`), key callbacks, program engine, screen rendering, function deck, `calculator_page()` |
| [keypad.py](keypad.py) | `tokenize`, `to_python`, `evaluate`, `backspace`, `format_number`, plus `DEVICE_CSS` |
| [programs.py](programs.py) | Function-key lists: `MATH_KEYS`, `PHYSICS_KEYS` `(id, label, subject, formula)` and `VISUAL_KEYS` `(id, label, plot kind)` |
| [calculations.py](calculations.py) | Formula `registry[subject][name]` built with `add()` / `F()`; `calculate()` and `fmt()` |
| [visualizations.py](visualizations.py) | `formula_plot(info)` (2D, by `plot` tag), `trig_plot`, `surface(kind, …)`, `projectile_3d`; `PLOT_OPTIONS`; `PLOT_LOCK` |
| [tests/test_keypad.py](tests/test_keypad.py) | Evaluator unit tests and AppTest UI flows |
| [tests/test_calculations.py](tests/test_calculations.py) | Smoke tests for every formula and plot, plus known answers |
| [docs/screenshots/](docs/screenshots) | Phone-size (390×844 @2×) images and the app QR code used by README.md; regenerate when the UI changes |
| [.streamlit/config.toml](.streamlit/config.toml) | Forces the black theme |

## 4. How it works

### Render order (`calculator_page`)

The screen container is **created first but filled last**. The keypad and deck are drawn, the open program is computed, and only then is the screen drawn into the earlier container. This lets the screen show results from the current run.

### Interaction model

Buttons use `on_click=` callbacks (`press_key`, `open_program`, `select_field`, `close_program`), so state changes before the rerun. Don't read `if st.button(...)` return values for calculator keys.

- **No program open:** keys edit `calc_expr`, and `=` evaluates it into `calc_result` / `calc_ans`.
- **Program open:** `press_key` delegates to `program_key`. Keys edit `calc_buffer` for the active field. `=` runs `commit_field` (validate, store, advance). The last `=` runs `keep_result_as_answer`.

### Session state

| Key | Meaning |
|-----|---------|
| `calc_expr`, `calc_result`, `calc_error` | Calculator line, result and error message |
| `calc_ans`, `calc_angle` | Last answer (`Ans`), `"Deg"` or `"Rad"` |
| `calc_program` | `None`, `{"type": "formula", "subject", "formula"}` or `{"type": "visual", "kind"}` |
| `calc_fields`, `calc_values`, `calc_active` | Input definitions, committed values, index of the selected field |
| `calc_buffer` | Text being typed for the active field (`None` = not editing) |
| `calc_prog_value` | Headline numeric result of the open program (feeds `Ans`) |
| `deck` | Selected function group radio: `"Math"`, `"Physics"` or `"3D"` |

### Widget and container keys (CSS hooks)

- **Keypad:** `num-*` (digits, `.`, `,`), `op-*` (`+ − × ÷ ^`), `fn-*` (functions, brackets, π, e, Ans, ⌫, Deg/Rad), `clear`, `equals`.
- **Function keys:** `prog-math-<id>`, `prog-phys-<id>`, `prog-viz-<id>`.
- **Input tiles:** `field-on-<i>` / `field-off-<i>`, and `close-prog`.
- **Containers:** `device`, `lcd` (idle) / `lcd-prog` (program open), `keys`, `panel`, `deck-panel`, `deck`.

Key prefixes drive the colours: `--cap*` variables for keycaps and `--glow`/`--ink` RGB triples for neon function keys.

## 5. Recipes

### Add a 3D surface

1. In `surface()` in [visualizations.py](visualizations.py), add an `elif kind=='Name':` branch that sets `Z`, or `X, Y, Z` for parametric shapes. Add `'Name'` to `PLOT_OPTIONS`.
2. Add `("id", "Label", "Name")` to `VISUAL_KEYS` in [programs.py](programs.py). Keep labels to 7 characters or fewer so they fit a phone key.
3. If it needs more than one Scale input, add `"Name": [(key, label, default, min, max), …]` to `VISUAL_FIELDS` in [app.py](app.py), and pass the values in `run_program`.
4. Tests: `test_every_function_key_runs` covers it automatically. The plot-type count message in `tests/test_calculations.py` may need updating.

### Add a formula program (Math or Physics)

1. Register it in [calculations.py](calculations.py) under the right `S='Subject'` block with `add(name, formula, expr, fields, fun, unit, note, plot)`. Build each field with `F(key, label, unit, default)`, or `kind='text'` for comma lists.
2. Only add it as a function key if it **has a plot** (`plot=` tag handled in `formula_plot`). Keys without a visual were removed on purpose.
3. Add `(id, label, subject, name)` to `MATH_KEYS` or `PHYSICS_KEYS`.
4. Add a known-answer assertion in `tests/test_calculations.py`.

### Add a keypad key or maths function

- **Layout:** edit the `KEYPAD` rows in [app.py](app.py). A tuple is `(widget_key, label, token)`. Escape Markdown characters in labels (for example `"\\+"`).
- **New function:** add the token to `TOKEN_RE` and `FUNCTION_TOKENS`, map it in `to_python`, and add a safe callable to the `functions` dict in `evaluate()`. Reject bad domains with `ValueError`.
- **Tests:** add evaluator tests, including one that the function rejects invalid input.

### Restyle

Edit `DEVICE_CSS` only. Scope rules under `.st-key-device`, `.st-key-deck-panel` and similar, so other widgets aren't affected. For the screen's Plotly charts, change the `screen=True` branch of `render_figure` (dark template, transparent paper, fixed camera).

## 6. Testing

```bash
python -m unittest discover -s tests -v
```

- UI tests use `streamlit.testing.v1.AppTest`. Use the `press(at, *keys)` helper in `tests/test_keypad.py`: it selects the right deck group before clicking a `prog-*` key, and fails on any exception.
- Every new behaviour needs a focused test that fails without your change.

### Visual check (do this for any layout or CSS change)

```bash
python -m streamlit run app.py --server.headless true --server.port 8599
```

Take screenshots at about 390×844 with Playwright (`pip install playwright && python -m playwright install chromium`). For WebGL, pass `--use-gl=swiftshader --enable-webgl --ignore-gpu-blocklist`. Check both `color_scheme="light"` and `"dark"`.

## 7. Known pitfalls

- **Restart the server after editing `keypad.py` or `programs.py`.** Streamlit's reload doesn't always re-import changed modules, so old CSS can persist.
- `st.segmented_control` breaks `AppTest` with a `ValueError`. The deck uses `st.radio`, styled as a pill switch.
- `st.tabs` doesn't keep the selected tab across reruns, which is why the deck is a radio with `key="deck"`.
- Don't make the device a fixed-height or internal-scroll box. Phones need normal page scrolling, with the screen above the keys.
- Matplotlib is process-global: build figures inside `PLOT_LOCK` (as `render_figure` does) and always `plt.close(fig)`.
- `formula_plot` and `surface` raise `ValueError` for bad inputs. Catch it and show the message on the screen; never crash.

## 8. Deployment

Live app: <https://pocketcalculator.streamlit.app/>. Students install it from the browser with Add to Home Screen, as described in the README. There is no custom web app manifest or service worker, so it needs an internet connection.

Push to `main`. Streamlit Community Cloud runs `app.py` with Python 3.12 and installs [requirements.txt](requirements.txt). There are no secrets, database or external APIs.

Local run:

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## 9. Definition of done

- [ ] Hard rules respected (section 2)
- [ ] Tests added and the full suite passes
- [ ] Phone-size screenshots checked in light and dark device modes
- [ ] [README.md](README.md) feature list and screenshots updated if user-visible
- [ ] [EXTENDING.md](EXTENDING.md) / this file updated if you changed architecture or conventions
