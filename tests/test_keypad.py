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
        for key in keys:
            at.button(key=key).click().run()
            self.assertFalse(len(at.exception), str(at.exception))
        return at

    def app(self):
        return AppTest.from_file(str(ROOT / "app.py"), default_timeout=30).run()

    def test_calculator_is_the_home_screen(self):
        at = self.app()
        self.assertEqual(at.radio[0].value, "Calculator")
        self.assertFalse(len(at.exception), str(at.exception))
        self.assertEqual(at.session_state["calc_program"], None)

    def test_function_keys_open_programs_on_screen(self):
        at = self.press(self.app(), "prog-phys-proj")
        self.assertEqual(at.session_state["calc_program"]["formula"], "Projectile motion")
        self.assertGreater(len(at.number_input), 0)
        self.assertTrue(at.session_state["calc_prog_value"] > 0)
        # Feed the headline result back into the keypad, then close the program.
        self.press(at, "ans-send")
        self.assertEqual(at.session_state["calc_expr"], "Ans")
        self.press(at, "close-prog")
        self.assertIsNone(at.session_state["calc_program"])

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
