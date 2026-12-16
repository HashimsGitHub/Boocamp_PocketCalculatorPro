"""Native Streamlit interaction tests (no browser or CSS needed)."""
import unittest
from pathlib import Path
from streamlit.testing.v1 import AppTest
from calculations import registry
from visualizations import PLOT_OPTIONS

ROOT = Path(__file__).resolve().parents[1]

class TestStreamlit(unittest.TestCase):
    def app(self):
        return AppTest.from_file(str(ROOT / "app.py"), default_timeout=30).run()

    def ok(self, at):
        self.assertFalse(len(at.exception), str(at.exception))
        self.assertFalse(len(at.error), str(at.error))

    def test_calculate_sine_and_switch_formula(self):
        at = self.app()
        self.ok(at)
        at.number_input[0].set_value(30)
        at.button[0].click().run()
        self.ok(at)
        self.assertIn("0.5", [el.value for el in at.markdown])
        at.selectbox[1].select("Tangent").run()
        self.assertFalse(any(el.value == "Result" for el in at.subheader))
        at.number_input[0].set_value(90)
        at.button[0].click().run()
        self.assertEqual(len(at.error), 1)
        self.assertFalse(len(at.exception))

    def test_all_formula_forms(self):
        at = self.app()
        for subject, formulas in registry.items():
            at.selectbox[0].select(subject).run()
            for name in formulas:
                with self.subTest(subject=subject, formula=name):
                    at.selectbox[1].select(name).run()
                    self.ok(at)
                    at.button[0].click().run()
                    self.ok(at)
                    self.assertTrue(any(el.value == "Result" for el in at.subheader))

    def test_visualization_modes(self):
        at = self.app()
        at.radio[0].set_value("Visualize").run()
        for kind in PLOT_OPTIONS:
            with self.subTest(plot=kind):
                at.selectbox[0].select(kind).run()
                self.ok(at)
                if kind != "Sine, cosine and tangent":
                    self.assertEqual(len(at.get("plotly_chart")), 1)
                    at.checkbox[0].check().run()
                    self.ok(at)
                    self.assertGreaterEqual(len(at.get("imgs")), 1)
                    at.checkbox[0].uncheck().run()
                    self.ok(at)
        at.radio[0].set_value("Learn").run()
        self.ok(at)

if __name__ == "__main__":
    unittest.main()
