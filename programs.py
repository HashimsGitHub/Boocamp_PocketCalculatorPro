"""Function keys for the Calculator deck.

Each entry is (key id, keycap label, subject, formula) for formula programs, or
(key id, keycap label, plot kind) for 3D / 2D visual programs.
"""

MATH_KEYS = [
    ("quad", "ax²+", "Algebra and geometry", "Quadratic equation"),
    ("lin", "ax+b", "Algebra and geometry", "Linear equation"),
    ("simul", "x,y", "Algebra and geometry", "Simultaneous equations"),
    ("sin", "sinθ", "Trigonometry", "Sine"),
    ("cos", "cosθ", "Trigonometry", "Cosine"),
    ("tan", "tanθ", "Trigonometry", "Tangent"),
    ("tri", "Tri", "Trigonometry", "Right triangle solver"),
    ("deriv", "d/dx", "Calculus (extension)", "Differentiate quadratic"),
    ("integ", "∫dx", "Calculus (extension)", "Definite integral (signed area)"),
    ("tline", "Tang", "Calculus (extension)", "Tangent line"),
    ("mean", "x̄", "Statistics and probability", "Mean"),
    ("regr", "Reg", "Statistics and probability", "Linear regression"),
]

PHYSICS_KEYS = [
    ("proj", "Proj", "Motion and mechanics", "Projectile motion"),
    ("suvv", "v=u+at", "Motion and mechanics", "SUVAT: final velocity"),
    ("suvs", "s=ut+", "Motion and mechanics", "SUVAT: displacement"),
    ("fma", "F=ma", "Motion and mechanics", "Newton second law"),
    ("ke", "KE", "Motion and mechanics", "Kinetic energy"),
    ("pe", "PE", "Motion and mechanics", "Gravitational potential energy"),
    ("ohmv", "V=IR", "Electricity, waves and optics", "Ohm law: voltage"),
    ("ohmi", "I=V/R", "Electricity, waves and optics", "Ohm law: current"),
    ("lambda", "λ", "Electricity, waves and optics", "Wavelength"),
    ("snell", "Snell", "Electricity, waves and optics", "Snell law"),
    ("gas", "PV=nRT", "Thermal physics and chemistry", "Ideal gas law: pressure"),
    ("heat", "Q=mcΔT", "Thermal physics and chemistry", "Specific heat"),
]

VISUAL_KEYS = [
    ("wave2d", "sin/cos", "Sine, cosine and tangent"),
    ("surf", "Surf", "Trigonometric surface"),
    ("parab", "Parab", "Paraboloid"),
    ("gauss", "Gauss", "Gaussian"),
    ("sphere", "Sphere", "Sphere"),
    ("cone", "Cone", "Cone"),
    ("cyl", "Cyl", "Cylinder"),
    ("proj3d", "Proj 3D", "3D projectile"),
]
