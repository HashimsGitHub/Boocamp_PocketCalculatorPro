"""Tests for the handheld Calculator page: evaluator and keypad flow."""
import math
import unittest
from pathlib import Path
from streamlit.testing.v1 import AppTest
import keypad

ROOT = Path(__file__).resolve().parents[1]


class TestEvaluator(unittest.TestCase):
    def test_precedence_and_symbols(self):
        self.assertEqual(keypad.evaluate("2+3×4"), 14)
        self.assertEqual(keypad.evaluate("2^3÷4−1"), 1)

    def test_functions_and_angle_modes(self):
        self.assertAlmostEqual(keypad.evaluate("sin(30)", "Deg"), 0.5)
        self.assertAlmostEqual(keypad.evaluate("sin(π÷6)", "Rad"), 0.5)
        self.assertAlmostEqual(keypad.evaluate("log(1000)+ln(e)+√(16)"), 8)

    def test_implicit_multiplication_and_auto_close(self):
        self.assertAlmostEqual(keypad.evaluate("2π"), 2 * math.pi)
        self.assertEqual(keypad.evaluate("3(4+1"), 15)
        self.assertEqual(keypad.evaluate("2Ans", ans=5), 10)

    def test_errors_are_value_errors(self):
        for text in ("1÷0", "√(−1)", "ln(0)", "tan(90)", "2+", "1)", "", "9^9999", "(−8)^0.5"):
            with self.assertRaises(ValueError, msg=text):
                keypad.evaluate(text)

    def test_python_syntax_is_rejected(self):
        for text in ("__import__('os')", "1;2", "2**3", "abs(1)"):
            with self.assertRaises(ValueError, msg=text):
                keypad.evaluate(text)

    def test_backspace_removes_whole_function_token(self):
        self.assertEqual(keypad.backspace("2+sin("), "2+")
        self.assertEqual(keypad.backspace("12"), "1")


class TestCalculatorPage(unittest.TestCase):
    def press(self, at, *keys):
        deck = {"prog-math-": "Math", "prog-phys-": "Physics", "prog-viz-": "3D"}
        for key in keys:
            for prefix, name in deck.items():
                if key.startswith(prefix):
                    at.radio(key="deck").set_value(name).run()
            at.button(key=key).click().run()
            self.assertFalse(len(at.exception), str(at.exception))
        return at

    def app(self):
        return AppTest.from_file(str(ROOT / "app.py"), default_timeout=30).run()

    def test_calculator_is_the_home_screen(self):
        at = self.app()
        self.assertFalse(len(at.exception), str(at.exception))
        self.assertEqual([r.key for r in at.radio], ["deck"])
        self.assertEqual(len(at.title), 0)
        self.assertEqual(len(at.expander), 0)
        self.assertEqual(at.session_state["calc_program"], None)

    def test_function_keys_take_input_from_the_keypad(self):
        at = self.press(self.app(), "prog-phys-proj")
        state = at.session_state
        self.assertEqual(state["calc_program"]["formula"], "Projectile motion")
        self.assertEqual(len(at.number_input), 0)
        self.assertEqual(len(at.text_input), 0)
        before = state["calc_prog_value"]
        # Type 3 0 then = (Enter): speed becomes 30 and the angle field is selected.
        self.press(at, "num-3", "num-0", "equals")
        self.assertEqual(state["calc_values"]["v"], 30)
        self.assertEqual(state["calc_active"], 1)
        self.assertNotEqual(state["calc_prog_value"], before)
        # Expressions work in fields, and the last Enter hands the result to Ans.
        self.press(at, "num-9", "num-0", "op-sub", "num-3", "num-0", "equals")
        self.assertEqual(state["calc_values"]["a"], 60)
        self.assertGreater(state["calc_ans"], 0)
        self.press(at, "close-prog")
        self.assertIsNone(state["calc_program"])
        self.assertEqual(state["calc_result"], keypad.format_number(state["calc_ans"]))

    def test_field_validation_and_selection(self):
        at = self.press(self.app(), "prog-viz-proj3d", "num-9", "num-9", "equals")
        state = at.session_state
        self.assertIn("from 5 to 50", state["calc_error"])
        self.assertEqual(state["calc_active"], 0)
        self.press(at, "fn-back", "equals")
        self.assertEqual(state["calc_values"]["v"], 9)
        at.button(key="field-off-2").click().run()
        self.assertEqual(state["calc_active"], 2)

    def test_list_fields_accept_commas(self):
        at = self.press(self.app(), "prog-math-mean", "num-2", "num-comma", "num-4", "num-comma", "num-9", "equals")
        self.assertEqual(at.session_state["calc_values"]["text"], "2,4,9")
        self.assertEqual(at.session_state["calc_prog_value"], 5.0)

    def test_every_function_key_runs(self):
        import programs
        for group, keys in (("math", programs.MATH_KEYS), ("phys", programs.PHYSICS_KEYS),
                            ("viz", programs.VISUAL_KEYS)):
            for entry in keys:
                at = self.press(self.app(), f"prog-{group}-{entry[0]}")
                self.assertIsNotNone(at.session_state["calc_program"], entry)
                self.assertFalse(len(at.error), (entry, str(at.error)))

    def test_keypad_calculation_and_chaining(self):
        at = self.press(self.app(), "num-7", "op-mul", "num-6", "equals")
        self.assertEqual(at.session_state["calc_result"], "42")
        self.press(at, "op-add", "num-8", "equals")
        self.assertEqual(at.session_state["calc_expr"], "Ans+8")
        self.assertEqual(at.session_state["calc_result"], "50")

    def test_error_clear_and_angle_toggle(self):
        at = self.press(self.app(), "num-1", "op-div", "num-0", "equals")
        self.assertEqual(at.session_state["calc_error"], "Cannot divide by zero.")
        self.press(at, "clear", "fn-angle")
        self.assertEqual(at.session_state["calc_expr"], "")
        self.assertEqual(at.session_state["calc_angle"], "Rad")
        self.assertEqual(at.session_state["calc_error"], "")


if __name__ == "__main__":
    unittest.main()
