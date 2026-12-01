import re
import unittest
from pathlib import Path

CSS_PATH = Path(__file__).resolve().parent.parent / "styles.css"

TOKENS = {
    "--violet": "#8D00FF",
    "--orange": "#F85B19",
    "--bg": "#FEF8E9",
    "--sky": "#61D1F9",
    "--skin": "#FFC599",
    "--ink": "#1E0A2E",
    "--white": "#FFFFFF",
}


def read_css() -> str:
    return CSS_PATH.read_text(encoding="utf-8")


class StylesTest(unittest.TestCase):
    def setUp(self):
        self.css = read_css()

    def test_tokens(self):
        for name, value in TOKENS.items():
            with self.subTest(token=name):
                self.assertRegex(self.css, rf"(?i){re.escape(name)}\s*:\s*{re.escape(value)}\b")

    def test_font_fallbacks(self):
        self.assertRegex(self.css, r"'Lilita One',\s*system-ui")
        self.assertRegex(self.css, r"'Gochi Hand',\s*cursive")

    def test_focus_visible_rule(self):
        self.assertRegex(self.css, r":focus-visible\s*\{[^}]*outline\s*:")

    def test_nav_focus_visible_contrasts_with_navbar(self):
        rule = re.search(r"\.nav\s+:focus-visible\s*\{([^}]*)\}", self.css)
        self.assertIsNotNone(rule, "navbar needs its own :focus-visible rule (navbar bg is violet)")
        color = re.search(r"outline(?:-color)?\s*:[^;]*?(var\(--[\w-]+\)|#[0-9a-fA-F]{3,6})", rule.group(1))
        self.assertIsNotNone(color)
        self.assertNotEqual(color.group(1), "var(--violet)")

    def test_reduced_motion_rule(self):
        match = re.search(r"@media\s*\(prefers-reduced-motion:\s*reduce\)\s*\{(.*?)\}\s*\}", self.css, re.S)
        self.assertIsNotNone(match, "missing prefers-reduced-motion media query")
        self.assertIn("transition: none", match.group(1))

    def test_no_soft_shadows(self):
        custom_props = dict(re.findall(r"(--[\w-]+)\s*:\s*([^;]+);", self.css))
        shadows = re.findall(r"box-shadow\s*:\s*([^;]+);", self.css)
        self.assertTrue(shadows, "expected at least one box-shadow")
        for value in shadows:
            resolved = value.strip()
            var = re.fullmatch(r"var\((--[\w-]+)\)", resolved)
            if var:
                resolved = custom_props[var.group(1)].strip()
            with self.subTest(shadow=value):
                self.assertRegex(resolved, r"^-?\d+px -?\d+px 0 ")


if __name__ == "__main__":
    unittest.main()
