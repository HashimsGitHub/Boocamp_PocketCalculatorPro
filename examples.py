"""Curated examples for the STEM Pocket Lab calculator gallery.

Each example demonstrates a specific calculator with a meaningful pre-filled
demonstration and a small preview plot.
"""

EXAMPLES = [
    # Physics: Projectile motion
    {
        "id": "projectile_45",
        "category": "Physics",
        "title": "Projectile at 45°",
        "subtitle": "20 m/s, optimal angle — peak height and range",
        "subject": "Motion and mechanics",
        "formula": "Projectile motion",
        "inputs": {"v": 20, "a": 45},
        "description": "Classic 45° launch: greatest range for a given speed."
    },
    {
        "id": "projectile_30",
        "category": "Physics",
        "title": "Projectile at 30°",
        "subtitle": "20 m/s, shallow angle — faster horizontal motion",
        "subject": "Motion and mechanics",
        "formula": "Projectile motion",
        "inputs": {"v": 20, "a": 30},
        "description": "Compare with 45°: same speed, shallower angle."
    },
    {
        "id": "projectile_60",
        "category": "Physics",
        "title": "Projectile at 60°",
        "subtitle": "20 m/s, steep angle — higher but shorter range",
        "subject": "Motion and mechanics",
        "formula": "Projectile motion",
        "inputs": {"v": 20, "a": 60},
        "description": "High arc: maximum height > range (compare 30°)."
    },

    # Electricity: Ohm's law
    {
        "id": "ohm_12v_6ohm",
        "category": "Electricity",
        "title": "12V through 6Ω",
        "subtitle": "Ohm's law: voltage, resistance, and current",
        "subject": "Electricity, waves and optics",
        "formula": "Ohm law: current",
        "inputs": {"v": 12, "r": 6},
        "description": "Classic circuit: 12V source, 6Ω load → 2A current."
    },
    {
        "id": "ohm_voltage_drop",
        "category": "Electricity",
        "title": "Voltage at 2A through 4Ω",
        "subtitle": "Find the voltage drop across the resistor",
        "subject": "Electricity, waves and optics",
        "formula": "Ohm law: voltage",
        "inputs": {"i": 2, "r": 4},
        "description": "Reverse calculation: 2A through 4Ω → 8V drop."
    },

    # Trigonometry
    {
        "id": "sin_30",
        "category": "Trigonometry",
        "title": "sin 30° and cos 60°",
        "subtitle": "Special angles on the unit circle — exact values",
        "subject": "Trigonometry",
        "formula": "Sine",
        "inputs": {"a": 30},
        "description": "sin 30° = 0.5; complementary to cos 60°."
    },
    {
        "id": "tan_45",
        "category": "Trigonometry",
        "title": "tan 45° and unit slope",
        "subtitle": "45° angle: tangent = 1 (1:1 slope)",
        "subject": "Trigonometry",
        "formula": "Tangent",
        "inputs": {"a": 45},
        "description": "tan 45° = 1; the angle of perfect slope."
    },

    # Algebra: Quadratic equation
    {
        "id": "quadratic_roots",
        "category": "Algebra",
        "title": "Solve x² − 7x + 12 = 0",
        "subtitle": "Quadratic formula: roots, discriminant, and graph",
        "subject": "Algebra and geometry",
        "formula": "Quadratic equation",
        "inputs": {"a": 1, "b": -7, "c": 12},
        "description": "Factors to (x−3)(x−4) = 0 → roots at 3 and 4."
    },
    {
        "id": "quadratic_no_roots",
        "category": "Algebra",
        "title": "x² + 2x + 5 = 0",
        "subtitle": "No real roots — discriminant < 0, complex solutions",
        "subject": "Algebra and geometry",
        "formula": "Quadratic equation",
        "inputs": {"a": 1, "b": 2, "c": 5},
        "description": "Negative discriminant: parabola never crosses x-axis."
    },

    # Geometry: Shapes
    {
        "id": "cylinder_volume",
        "category": "Geometry",
        "title": "Cylinder volume (r=3m, h=4m)",
        "subtitle": "V = πr²h: storage tank capacity",
        "subject": "Algebra and geometry",
        "formula": "Cylinder",
        "inputs": {"r": 3, "h": 4},
        "description": "V ≈ 113 m³; common for tanks and pipes."
    },
    {
        "id": "sphere_volume",
        "category": "Geometry",
        "title": "Sphere volume (r=2m)",
        "subtitle": "V = 4πr³/3: ball, planet, drop",
        "subject": "Algebra and geometry",
        "formula": "Sphere",
        "inputs": {"r": 2, "h": 0},  # h is unused for sphere
        "description": "V ≈ 33.5 m³; compare to cylinder."
    },

    # Right triangle
    {
        "id": "right_triangle_30",
        "category": "Trigonometry",
        "title": "Right triangle with 30° angle",
        "subtitle": "Hypotenuse and angle → opposite and adjacent sides",
        "subject": "Trigonometry",
        "formula": "Right triangle solver",
        "inputs": {"h": 10, "a": 30},
        "description": "h=10m, θ=30° → opp=5m, adj≈8.66m (30-60-90 triangle)."
    },

    # Waves and periodic motion
    {
        "id": "wave_frequency",
        "category": "Waves",
        "title": "50 Hz AC power wave",
        "subtitle": "Frequency = 50 Hz (European standard) — period and shape",
        "subject": "Electricity, waves and optics",
        "formula": "Period",
        "inputs": {"f": 50},
        "description": "T = 20 ms; standard power grid frequency."
    },
    {
        "id": "wave_speed",
        "category": "Waves",
        "title": "Sound wave: 340 m/s, 1000 Hz",
        "subtitle": "v = fλ: speed, frequency, wavelength",
        "subject": "Electricity, waves and optics",
        "formula": "Wavelength",
        "inputs": {"v": 340, "f": 1000},
        "description": "λ ≈ 34 cm; audible frequency in air."
    },

    # Statistics
    {
        "id": "statistics_scores",
        "category": "Statistics",
        "title": "Class test scores: 65, 72, 72, 85, 90",
        "subtitle": "Mean, median, mode — analyze a dataset",
        "subject": "Statistics and probability",
        "formula": "Mean",
        "inputs": {"text": "65, 72, 72, 85, 90"},
        "description": "Mean=76.8, median=72, mode=72 (repeats)."
    },

    # Energy and power
    {
        "id": "kinetic_energy_ball",
        "category": "Energy",
        "title": "Kinetic energy: 2 kg ball at 10 m/s",
        "subtitle": "KE = ½mv²: how much motion energy?",
        "subject": "Motion and mechanics",
        "formula": "Kinetic energy",
        "inputs": {"mass": 2, "v": 10},
        "description": "KE = 100 J; compare potential energy of same ball at 10 m."
    },
]


def get_example(example_id):
    """Return the example dict for a given ID, or None."""
    for ex in EXAMPLES:
        if ex["id"] == example_id:
            return ex
    return None


def examples_by_category():
    """Group examples into ordered categories."""
    from collections import defaultdict
    groups = defaultdict(list)
    seen_categories = []
    for ex in EXAMPLES:
        cat = ex["category"]
        if cat not in seen_categories:
            seen_categories.append(cat)
        groups[cat].append(ex)
    return [(cat, groups[cat]) for cat in seen_categories]
