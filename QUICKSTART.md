# STEM Pocket Lab v2.0 — Quick Start Guide

## What's New? 🎉

STEM Pocket Lab is now a **gallery-first graphing calculator** that feels like Desmos or a TI-84, not a web form.

### Three Big Changes

1. **Gallery Home**: Open the app → see 16 curated examples with live preview plots
2. **Live Graphs**: Change a number → graph updates instantly (no "Calculate" button)
3. **Example Learning**: Each example teaches a key concept (e.g., "Compare projectiles at 30°, 45°, 60°")

---

## First Time Using It?

### On Desktop

1. Open the app
2. You'll see a 2-column grid of example cards (Physics, Algebra, Trigonometry, etc.)
3. Each card shows:
   - Example title and description
   - A small preview graph
   - An "Open" button
4. Tap any "Open" button to open that calculator
5. The calculator shows the formula, pre-filled inputs, and a live graph
6. **Change any value** → graph updates instantly
7. Tap "← Back to gallery" to return and try another example

### On Mobile

Same flow, but:
- Cards stack in a single column (no scrolling horizontally)
- Preview graphs are optimized for small screens
- 3D plots default to static mode (faster on phones); you can toggle "Use static 3D preview"

---

## The Four Tabs

### 🎨 Gallery (Default)
16 carefully chosen examples organized by category. Each has a live preview plot. Perfect for learning.

### 🔍 Browse all
The classic interface: subject dropdown → formula dropdown → inputs → Calculate button. Use this if you want to explore all 118 formulas.

### 📊 Visualize
8 interactive 3D plots (sine/cosine, trigonometric surfaces, projectiles, etc.). Play with sliders to see how they change.

### 📚 Learn
Tips and project info.

---

## Example Gallery

| Category | Examples |
|----------|----------|
| **Physics** | Projectile at 30°/45°/60°, Kinetic energy, Wave frequency |
| **Electricity** | Ohm's law (current & voltage), 50 Hz AC power |
| **Trigonometry** | sin 30°, tan 45°, Right triangle solver |
| **Algebra** | Quadratic roots (real & complex discriminants) |
| **Geometry** | Cylinder, sphere, triangle volumes |
| **Waves** | Sound wave wavelength |
| **Statistics** | Mean/median/mode from dataset |

---

## Why This Design?

**Old design**: Dropdown → Dropdown → Inputs → Click "Calculate"
- Feels like a web form
- 3–4 taps before anything interesting happens
- Hard to compare formulas

**New design**: Gallery → Tap "Open" → Live graph updates as you type
- Feels like a real graphing calculator
- Example output is visible immediately
- No "submit" step—just explore

---

## Mobile Testing Checklist

- [ ] Open in portrait mode (phone)
- [ ] Scroll through gallery—no horizontal scrolling
- [ ] Tap "Open" on a physics example
- [ ] Change a number—graph updates instantly
- [ ] Tap "Back to gallery"
- [ ] Switch to Visualize tab, rotate a 3D plot
- [ ] Try "Use static 3D preview" if 3D is slow
- [ ] No page scrolling issues

---

## For Teachers

Use STEM Pocket Lab to:
- **Visualize concepts**: "Let's compare projectiles at 30°, 45°, 60°"
- **Explore relationships**: Change Ohm's law voltage and see current change live
- **Self-test**: "Predict sin 30°, then check the graph"
- **Build intuition**: Interactive 3D plots show why parabolas and paraboloids matter

---

## For Developers

Want to add your own formula?

1. Add it to `calculations.py` with units, formula, and inputs
2. Add a test to `tests/test_calculations.py`
3. *(Optional)* Add a **curated example** to `examples.py` so it appears in the gallery
4. Commit and push to GitHub—Streamlit Community Cloud will auto-deploy

---

## Keyboard Tips

- **Text input** (for datasets): Enter comma-separated values, e.g. `65, 72, 85, 90`
- **Number input**: Type a number or use the increment/decrement arrows
- **Slider** (3D plots): Drag left/right to adjust, or tap to focus and use arrow keys

---

## Troubleshooting

**Q: The 3D plot is sluggish on my phone**
A: Check "Use static 3D preview" to switch to Matplotlib (non-interactive but faster)

**Q: I can't find a specific formula**
A: Tap "Browse all" tab → search through the subject/formula dropdowns

**Q: The graph isn't updating when I change values**
A: Try refreshing the page (Ctrl+R or Cmd+R) or clearing Streamlit cache (menu → "Rerun")

**Q: I want to compare two examples**
A: Open an example, note the values/graph, go back to gallery, open another. The two browsers side-by-side won't work in this version, but you can mentally compare.

---

## What's Under the Hood?

- **Frontend**: Streamlit (native Streamlit widgets, one CSS block for the Calculator page, no JavaScript)
- **Math engine**: Python + NumPy + SymPy
- **Plotting**: Matplotlib (static) + Plotly (interactive 3D)
- **Hosting**: Streamlit Community Cloud (or your own server)
- **No backend**: No database, accounts, or APIs

---

## Share Feedback

Found a bug or have a feature idea? Open an issue on GitHub:
https://github.com/HashimsGitHub/Boocamp_PocketCalculatorPro

---

**Enjoy exploring STEM! 🚀**
