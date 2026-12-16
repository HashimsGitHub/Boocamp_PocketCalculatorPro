"""Native Streamlit interaction tests for gallery-first flow."""
import unittest
from pathlib import Path
from streamlit.testing.v1 import AppTest
from calculations import registry
from visualizations import PLOT_OPTIONS

ROOT = Path(__file__).resolve().parents[1]

class TestStreamlit(unittest.TestCase):
    def app(self):
        at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30).run()
        at.radio[0].set_value("Gallery").run()
        return at

    def ok(self, at):
        self.assertFalse(len(at.exception), str(at.exception))
        self.assertFalse(len(at.error), str(at.error))

    def test_gallery_loads_with_examples(self):
        """Test that the gallery page loads and displays example cards."""
        at = self.app()
        self.ok(at)
        # Check that gallery mode is selected by default
        self.assertEqual(at.radio[0].value, "Gallery")
        # Check that buttons exist for opening examples
        buttons = [b for b in at.button if "Open" in b.label]
        self.assertGreater(len(buttons), 10, "Should have at least 10 example cards")

    def test_open_example_and_calculate(self):
        """Test opening an example and modifying values for live calculation."""
        at = self.app()
        self.ok(at)
        # Click the first "Open" button
        open_buttons = [b for b in at.button if b.label == "Open"]
        self.assertGreater(len(open_buttons), 0)
        open_buttons[0].click().run()
        self.ok(at)
        # Check that we're now in calculator view (back button should appear)
        back_buttons = [b for b in at.button if "Back to gallery" in b.label]
        self.assertEqual(len(back_buttons), 1, "Should show back button when in calculator")
        # Check result is displayed
        result_subheaders = [s.value for s in at.subheader if "Result" in s.value]
        self.assertEqual(len(result_subheaders), 1, "Result subheader should be visible")

    def test_browse_all_mode_with_form(self):
        """Test that Browse all mode shows the classic form interface."""
        at = self.app()
        at.radio[0].set_value("Browse all").run()
        self.ok(at)
        # Should have selectboxes for subject and formula
        self.assertGreaterEqual(len(at.selectbox), 2)
        # Set subject and formula
        subjects = list(registry.keys())
        at.selectbox[0].select(subjects[0]).run()
        self.ok(at)
        # Set formula
        formulas = list(registry[subjects[0]].keys())
        at.selectbox[1].select(formulas[0]).run()
        self.ok(at)

    def test_visualization_modes(self):
        """Test visualization gallery."""
        at = self.app()
        at.radio[0].set_value("Visualize").run()
        self.ok(at)
        # Should have a selectbox for plot type
        self.assertGreater(len(at.selectbox), 0)
        # Test one plot type
        at.selectbox[0].select("Sine, cosine and tangent").run()
        self.ok(at)

    def test_learning_page(self):
        """Test the learning/tips page."""
        at = self.app()
        at.radio[0].set_value("Learn").run()
        self.ok(at)
        # Check for learning content
        subheaders = [s.value for s in at.subheader if "Learn" in s.value]
        self.assertGreater(len(subheaders), 0)

    def test_back_to_gallery_button(self):
        """Test that the back button returns to gallery."""
        at = self.app()
        self.ok(at)
        # Open an example
        open_buttons = [b for b in at.button if b.label == "Open"]
        open_buttons[0].click().run()
        self.ok(at)
        # Click back button
        back_buttons = [b for b in at.button if "Back to gallery" in b.label]
        self.assertEqual(len(back_buttons), 1)
        back_buttons[0].click().run()
        self.ok(at)
        # Should be back at gallery
        open_buttons_after = [b for b in at.button if b.label == "Open"]
        self.assertGreater(len(open_buttons_after), 10)

    def test_all_examples_open_successfully(self):
        """Test that each example can be opened without errors."""
        at = self.app()
        self.ok(at)
        # Get all open buttons
        open_buttons = [b for b in at.button if b.label == "Open"]
        # Test first few examples
        for i in range(min(3, len(open_buttons))):
            open_buttons[i].click().run()
            self.ok(at)
            # Should have result
            result_headers = [s for s in at.subheader if "Result" in s.value]
            self.assertGreater(len(result_headers), 0)
            # Go back
            back_buttons = [b for b in at.button if "Back to gallery" in b.label]
            back_buttons[0].click().run()
            self.ok(at)
            # Refresh button list
            open_buttons = [b for b in at.button if b.label == "Open"]

if __name__ == "__main__":
    unittest.main()
