# STEM Pocket Lab

A mobile-first handheld scientific calculator for high-school students. The top half of the device is a dark display that shows results, graphs and colourful 3D visuals; the bottom half is the keypad. Every input is typed on the keypad.

## Features

- **Scientific keypad**: sin/cos/tan, ln/log, √, ^, π, e, Ans, brackets, Deg/Rad. Brackets close automatically and `2π` or `3(4+1)` multiply implicitly.
- **Function keys**: Math (quadratics, linear and simultaneous equations, trig, right triangle, integral, tangent line, mean, regression), Physics (projectile, SUVAT, Ohm's law) and 3D (surface, ripple, saddle, peaks, torus, paraboloid, Gaussian, sphere, cone, cylinder, 3D projectile). Each opens on the display with a live graph.
- **Keypad-only input**: opening a function lists its inputs. Type a value or an expression (for example `90−30`) and press `=` to confirm and move to the next input. The graph updates while you type, and the last `=` hands the result to `Ans`. Tap an input to select it again.
- **Interactive 3D**: drag to rotate and pinch to zoom the colourful Plotly surfaces.
- **Native widgets, minimal CSS, no JavaScript**: every control is a native Streamlit widget. The only custom styling is one CSS block in `keypad.py` (targeting `st-key-<key>` classes) that gives the page its device look.
- **No backend required**: No database, secrets, account registration, or API keys.

## Repository layout

```text
app.py                 # Streamlit application (entry point): keypad, display, programs
keypad.py              # Safe expression evaluator + device CSS
programs.py            # Function-key definitions (math, physics, 3D)
calculations.py        # Formula registry and calculation engine
visualizations.py      # Matplotlib and Plotly figure builders
requirements.txt       # Pinned dependencies
README.md              # Setup and deployment
EXTENDING.md           # Guide for students extending the app with a coding agent
.gitignore             # Keep caches and secrets out of Git
.streamlit/config.toml # Forces the black theme regardless of phone light/dark mode
tests/
  test_calculations.py # Formula regression and chart tests
  test_keypad.py       # Expression evaluator and keypad/program flow
```

## Run on your own computer

Use Python **3.12** (the version used for local testing). In VS Code or a terminal, open the folder containing app.py.

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# Linux / macOS (instead):
# source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the URL printed in the terminal, normally http://localhost:8501.

## Deploy from GitHub to Streamlit Community Cloud

1. Create a GitHub repository named e.g. `stem-pocket-lab`.
2. Extract the project ZIP. Upload **the files and tests folder at the repository root**, not an extra enclosing folder and not the ZIP itself. Include the hidden `.gitignore` if using Git or GitHub Desktop. The app does not depend on it at runtime.
3. Commit to your `main` branch.
4. Go to https://share.streamlit.io, sign in and connect your GitHub account.
5. Select **Create app** and choose the repository and branch.
6. Set the main file path to **app.py**. In advanced settings choose Python **3.12**, if available.
7. Choose an available subdomain and deploy. Streamlit installs the packages from requirements.txt.
8. Open the resulting HTTPS URL on your phone and test the calculator, interactive plot and static preview.

Official deployment documentation:
- https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy
- https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/app-dependencies

### Mobile and PWA scope

This version is a responsive, online web application hosted by Streamlit. You can try your mobile browser's Add to Home Screen / Install option (the behaviour depends on browser support). It does **not** ship a custom web app manifest, service worker, offline support or standalone PWA wrapper. A true PWA installation can be added as a separate hosting/wrapper project later without modifying Streamlit's native controls. An internet connection is required for Streamlit calculations.

### Mobile testing checklist

- Open the app in portrait mode; the display should sit above the keypad and the keys should scroll on their own.
- Calculate `sin(30)` in Deg mode (expected 0.5) and `1÷0` (expected an error on the display).
- Open each function key, type its inputs with the keypad and press `=`; check the graph on the display updates.
- Open each 3D key; drag to rotate and pinch to zoom.
- Verify there is no horizontal page scrolling on your device.

## Regression tests

From the repository root:

```bash
python -m unittest discover -s tests -v
```

Tests validate:
- The expression evaluator (precedence, functions, Deg/Rad, implicit multiplication, errors, rejection of Python syntax).
- Keypad calculations, `Ans` chaining and error handling.
- Every function key opens and runs with keypad-only input, including validation and comma-separated lists.
- All 118 formulas, known answers, invalid inputs and every plot type in the calculation engine.

## For students: extend using AI vibe coding

See [EXTENDING.md](EXTENDING.md) for ready-to-paste coding-agent prompts (new 3D shapes, formulas, keys and styling).


1. Add one formula to [calculations.py](/workspaces/Boocamp_PocketCalculatorPro/calculations.py); define its inputs, units, equation, and return value.
2. Add a known-answer case to [tests/test_calculations.py](/workspaces/Boocamp_PocketCalculatorPro/tests/test_calculations.py) and run the suite.
3. Give it a plot in [visualizations.py](/workspaces/Boocamp_PocketCalculatorPro/visualizations.py) and register it in the formula's `plot=` field.
4. Add a function key for it in [programs.py](/workspaces/Boocamp_PocketCalculatorPro/programs.py). Its inputs come from the formula's fields and are typed on the keypad.
5. Commit and push to GitHub. Keep [app.py](/workspaces/Boocamp_PocketCalculatorPro/app.py) native: use Streamlit widgets for every interactive control, and keep custom CSS confined to `keypad.py`.

The formulas use simplified high-school scientific models. Check the units and assumptions for each calculation; this is a learning tool, not professional engineering software.
