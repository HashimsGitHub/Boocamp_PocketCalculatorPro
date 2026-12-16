# STEM Pocket Lab v2.0 — User Experience Flow

## Home Page: Gallery View (Default)

```
┌─────────────────────────────────────────┐
│          STEM Pocket Lab                │
│    Scientific calculator & visualizer   │
├─────────────────────────────────────────┤
│ [Gallery] [Browse all] [Visualize] [Learn]  ← Navigation
├─────────────────────────────────────────┤
│            Pick a calculator            │
├─────────────────────────────────────────┤
│        📊 PHYSICS (category)            │
├──────────────────┬──────────────────┐
│ ┌──────────────┐ │ ┌──────────────┐ │
│ │ Projectile   │ │ │ Projectile   │ │
│ │ at 45°       │ │ │ at 30°       │ │
│ │              │ │ │              │ │
│ │ [Graph]      │ │ │ [Graph]      │ │
│ │              │ │ │              │ │
│ │ [Open]       │ │ │ [Open]       │ │
│ └──────────────┘ │ └──────────────┘ │
├──────────────────┼──────────────────┤
│ ┌──────────────┐ │ ┌──────────────┐ │
│ │ Kinetic      │ │ │ Wave         │ │
│ │ energy       │ │ │ frequency    │ │
│ │              │ │ │              │ │
│ │ [Graph]      │ │ │ [Graph]      │ │
│ │              │ │ │              │ │
│ │ [Open]       │ │ │ [Open]       │ │
│ └──────────────┘ │ └──────────────┘ │
└──────────────────┴──────────────────┘
      
      ↓ [Swipe down for more categories]
      
┌─────────────────────────────────────────┐
│        🧮 ALGEBRA & GEOMETRY            │
│          [4 example cards]              │
├─────────────────────────────────────────┤
│        🧪 ELECTRICITY & WAVES           │
│          [3 example cards]              │
└─────────────────────────────────────────┘
```

## Calculator View: Live Updates (After tapping "Open")

```
┌─────────────────────────────────────────┐
│ [← Back to gallery]                     │
├─────────────────────────────────────────┤
│      Projectile at 45°                  │
│ Classic 45° launch: greatest range      │
│ for a given speed.                      │
├─────────────────────────────────────────┤
│          Formula                        │
│ Max height: h = (v²sin²θ)/(2g)          │
│ Range: R = (v²sin(2θ))/g                │
│ Time of flight: t = (2v sinθ)/g         │
├─────────────────────────────────────────┤
│        Adjust values                    │
│ Launch speed (m/s)        [20.0  ]◀──┐  │
│ Launch angle (°)          [45.0  ]◀──┤  │ ← User can tap to edit
│                                       │
│ [As user types, graph updates live]   │
│                                       │
├─────────────────────────────────────────┤
│           Result                        │
│ ┌─────────────────────────────────────┐ │
│ │ Max height (m)       10.19          │ │
│ │ Range (m)            40.76          │ │
│ │ Time of flight (s)    2.86          │ │
│ │                                     │ │
│ │ Substitution                        │ │
│ │ h = (20²×0.707²)/(2×9.81) = 10.2 m  │ │
│ └─────────────────────────────────────┘ │
├─────────────────────────────────────────┤
│          [Interactive 3D Plot]          │
│                                         │
│         ╱│\                             │
│        ╱ │ \  ← Trajectory curve        │
│       ╱  │  \                           │
│      ╱   │   \___                       │
│      ════════════                       │
│                                         │
│  💡 Tip: Drag to rotate, pinch to zoom  │
│  [✓ Use static 3D preview] ← for phones │
└─────────────────────────────────────────┘
```

## Mode Navigation

```
┌─────────────────────┐
│ Main Navigation     │
├─────────────────────┤
│ [Gallery]           │  ← Default: Example cards
│ [Browse all]        │  ← Classic: Subject → Formula → Inputs → Calculate button
│ [Visualize]         │  ← 8 interactive plot types (trig, 3D, etc)
│ [Learn]             │  ← Tips + project info
└─────────────────────┘
     ↓
┌─────────────────────────────────────────┐
│ Always-active overlay:                  │
│ If open_calculator is in session_state, │
│ show Calculator View regardless of mode │
│                                         │
│ (User can tap [Gallery] tab, but the   │
│  back button still appears—intuitive)  │
└─────────────────────────────────────────┘
```

## Mobile Responsiveness

### Desktop (2 columns)
```
┌──────────────────┬──────────────────┐
│   Card 1         │   Card 2         │
│   [Graph]        │   [Graph]        │
│   [Open]         │   [Open]         │
└──────────────────┴──────────────────┘
```

### Mobile (1 column, full-width)
```
┌─────────────────────────────────────┐
│   Card 1                            │
│   [Graph]                           │
│   [Open]                            │
├─────────────────────────────────────┤
│   Card 2                            │
│   [Graph]                           │
│   [Open]                            │
└─────────────────────────────────────┘
```

## Key Interactions

| Action | Result |
|--------|--------|
| Tap "Open" on card | Scroll to calculator view, pre-filled with example |
| Type new value in calculator | Graph updates instantly (live) |
| Tap "Back to gallery" | Return to card grid, state cleared |
| Switch mode (Gallery ↔ Browse all) | Session state resets |
| Rotate 3D plot | Plotly interactive (or static camera on mobile) |
| Check "Use static 3D preview" | Switch to static Matplotlib with sliders |

## Example Categories (Organized for Discovery)

1. **Physics** (3 projectiles, energy, waves)
2. **Electricity** (Ohm's law, AC frequency)
3. **Trigonometry** (sin, tan, right triangle)
4. **Algebra** (Quadratic roots, real + complex)
5. **Geometry** (Shapes: cylinder, sphere, triangle)
6. **Waves** (Wavelength, period)
7. **Statistics** (Mean, median, mode)
8. **Energy** (Kinetic, potential, power)

---

**Design Philosophy**: Make the **gallery and examples** the hero, not the calculators. Users see the value first (live graphs), then explore. This is what turns a web calculator into a "graphing calculator" experience. 🎯
