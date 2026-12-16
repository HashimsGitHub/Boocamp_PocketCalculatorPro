# STEM Pocket Lab

A mobile-first scientific calculator and visualization lab for high-school students, with a **gallery-first interface** that feels like a next-generation graphing calculator.

## Features

- **Gallery-first architecture**: 16 curated examples organized by category (Physics, Algebra, Trigonometry, Electricity, Waves, etc.), each with a live preview plot visible before you tap.
- **Live graph updates**: Change input values and see the graph update instantly—no "Calculate" button needed. Feels like Desmos or a TI-84.
- **118 calculations** across seven subjects (trigonometry, algebra and geometry, mechanics, electricity/waves/optics, thermal physics/chemistry, statistics/probability and optional calculus).
- **Eight visualization types**: sine/cosine/tangent, trigonometric surface, paraboloid, Gaussian, sphere, cone, cylinder, and 3D projectile, all interactive.
- **Full calculator registry**: Switch to "Browse all" mode to explore all 118 formulas with traditional dropdown menus.
- **Mobile-optimized**: Responsive Streamlit layout (2 columns on desktop → 1 on mobile), no horizontal scrolling.
- **Calculator home screen**: opens as a handheld scientific calculator (sin/cos/tan, ln/log, √, π, e, Ans, Deg/Rad). A dark display stays pinned while you scroll and doubles as a screen for live math and physics visuals.
- **Function keys**: Math (quadratics, trig, calculus, statistics), Physics (projectile, SUVAT, F=ma, Ohm, waves, gas law) and 3D keys (surfaces, sphere, cone, cylinder, 3D projectile). Tap a key, adjust its inputs and watch the screen update; "Use result as Ans" sends the result back to the keypad.
- **Native widgets, minimal CSS, no JavaScript**: every control is a native Streamlit widget. The only custom styling is one CSS block in `keypad.py` (targeting `st-key-<key>` classes) that gives the Calculator page its device look.
- **No backend required**: No database, secrets, account registration, or API keys.

## Repository layout

```text
app.py                 # Native Streamlit application (entry point)
examples.py            # 16 curated examples organized by category
keypad.py              # Safe expression evaluator + Calculator-page CSS
programs.py            # Function-key definitions (math, physics, 3D)
calculations.py        # Formula registry and calculation engine
visualizations.py      # Matplotlib and Plotly figure builders
requirements.txt       # Pinned dependencies
README.md              # Setup and deployment
.gitignore             # Keep caches and secrets out of Git
tests/
  test_calculations.py # Formula regression and chart tests
  test_app.py          # Streamlit AppTest interactions
  test_keypad.py       # Expression evaluator and keypad flow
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

- Open the app in mobile portrait mode and switch between Calculate / Visualize / Learn.
- Select one formula from each subject and enter values.
- Calculate sine 30° (expected 0.5); check tangent 90° shows an input error.
- Change formula, verify old answers do not remain visible.
- Select each 3D plot; drag to rotate and pinch to zoom.
- If WebGL is slow or unsupported, select Use static 3D preview; move the view sliders.
- Verify there is no horizontal page scrolling on your device.

## Regression tests

From the repository root:

```bash
python -m unittest discover -s tests -v
```

Tests validate:
- Gallery loads and displays 16+ example cards with preview plots.
- Each example can be opened successfully and shows live calculations.
- Example inputs update results without a form-submit step.
- Browse all mode lists all 118 formulas and allows form submission.
- Visualization gallery and Learning page load correctly.
- Back button returns to gallery without errors.
- All subjects, formulas, and input types work as expected.

## For students: extend using AI vibe coding

1. Add one formula to [calculations.py](/workspaces/Boocamp_PocketCalculatorPro/calculations.py); define its inputs, units, equation, and return value.
2. Add a known-answer case to [tests/test_calculations.py](/workspaces/Boocamp_PocketCalculatorPro/tests/test_calculations.py) and run the suite.
3. The formula automatically appears in the calculator menu because [app.py](/workspaces/Boocamp_PocketCalculatorPro/app.py) reads the registry.
4. **Optional**: Add a **curated example** to [examples.py](/workspaces/Boocamp_PocketCalculatorPro/examples.py) so your formula appears in the gallery. Include a meaningful title, subtitle, and input values that show why the formula matters (e.g., "30-60-90 triangle" for right triangle solver).
5. **Optional**: Add a graph to [visualizations.py](/workspaces/Boocamp_PocketCalculatorPro/visualizations.py) to help explain the concept. Register it in the formula's `plot=` field in [calculations.py](/workspaces/Boocamp_PocketCalculatorPro/calculations.py).
6. Commit and push to GitHub. Keep [app.py](/workspaces/Boocamp_PocketCalculatorPro/app.py) native: use Streamlit widgets for every interactive control, and keep custom CSS confined to `keypad.py`.

The formulas use simplified high-school scientific models. Check the units and assumptions for each calculation; this is a learning tool, not professional engineering software.

## Gallery examples

The 16 curated examples cover high-value concepts:

| Category | Examples |
|----------|----------|
| **Physics** | Projectile motion at 30°, 45°, 60°; kinetic energy; wave frequency; Ohm's law |
| **Algebra** | Quadratic roots and discriminant; simultaneous equations; arithmetic/geometric sequences |
| **Trigonometry** | sin 30°; tan 45°; right triangle solver with angles; unit circle identities |
| **Geometry** | Cylinder, sphere, and right triangle volume/area |
| **Electricity & Waves** | Ohm's law voltage and current; AC wave (50 Hz); wavelength (sound) |
| **Statistics** | Mean, median, mode from a dataset |

Each example has a **live preview plot** so users see the output before modifying anything. This "see before you calculate" design is what makes STEM Pocket Lab feel like a real graphing calculator, not a web form.
