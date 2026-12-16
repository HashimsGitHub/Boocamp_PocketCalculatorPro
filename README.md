# STEM Pocket Lab

A mobile-first scientific calculator and visualization lab for high-school students, converted from the working Google Colab notebook **STEM Pocket Lab v1.1**.

## Features

- 118 calculations across seven subjects (trigonometry, algebra and geometry, mechanics, electricity/waves/optics, thermal physics/chemistry, statistics/probability and optional calculus).
- Inputs labelled with units, formula, substituted values, results, and graphs where applicable.
- Eight visualization choices: sine/cosine/tangent, trigonometric surface, paraboloid, Gaussian, sphere, cone, cylinder, and 3D projectile.
- Interactive Plotly 3D plots and a native Matplotlib static preview option with camera controls.
- Single-column, centered mobile layout and native Streamlit controls. No custom CSS, JavaScript, HTML injection, third-party UI widgets, hidden toolbar, or theme overrides.
- No database, secrets, account registration, or API keys required by the application.

## Repository layout

```text
app.py                 # Native Streamlit application (entry point)
calculations.py        # Formula registry and calculation engine
visualizations.py      # Matplotlib and Plotly figure builders
requirements.txt       # Pinned dependencies
README.md              # Setup and deployment
.gitignore             # Keep caches and secrets out of Git
tests/
  test_calculations.py # Formula regression and chart tests
  test_app.py          # Streamlit AppTest interactions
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

Tests validate all 118 default calculations, 16 known answers, six invalid-input cases, all eight visualization types, all 118 native Streamlit form submissions, subject switching, error feedback, and interactive/static chart selections. No real browser is required to run these tests.

## For students: extend using AI vibe coding

1. Add one formula to calculations.py; define its inputs, units, equation, and return value.
2. Add a known-answer case to tests/test_calculations.py and run the suite.
3. The formula automatically appears in the calculator menu because app.py reads the registry.
4. Add a graph to visualizations.py only if it helps explain the concept.
5. Commit and push to GitHub. Keep app.py native: no CSS or HTML overrides, and use Streamlit widgets for every interactive control.

The formulas use simplified high-school scientific models. Check the units and assumptions for each calculation; this is a learning tool, not professional engineering software.
