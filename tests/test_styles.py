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

    def test_buttons_have_press_state(self):
        rule = re.search(r"\.btn:active\s*\{([^}]*)\}", self.css)
        self.assertIsNotNone(rule, "buttons need an instant :active state")
        self.assertIn("transform", rule.group(1))
        self.assertIn("transition-duration: 0s", rule.group(1))

    def test_hover_only_on_hover_devices(self):
        gate = r"@media\s*\(hover:\s*hover\)\s*and\s*\(pointer:\s*fine\)"
        outside = re.sub(gate + r"\s*\{(?:[^{}]*\{[^}]*\})*[^{}]*\}", "", self.css)
        self.assertNotRegex(outside, r":hover", "every :hover rule must sit inside the hover+fine-pointer media query")
        self.assertRegex(self.css, gate)

    def test_font_sizes_scale_with_user_setting(self):
        sizes = re.findall(r"font-size\s*:\s*([^;]+);", self.css)
        self.assertTrue(sizes)
        for value in sizes:
            with self.subTest(font_size=value):
                self.assertNotRegex(value, r"\d+px", "font sizes must use rem so they follow the user's text size")

    def test_large_display_text_is_tracked_tight(self):
        for selector in (r"\.popup__when", r"\.hero h1"):
            with self.subTest(selector=selector):
                rule = re.search(selector + r"\s*\{([^}]*)\}", self.css)
                self.assertIsNotNone(rule)
                self.assertRegex(rule.group(1), r"letter-spacing\s*:\s*-0\.0\d+em")

    def test_header_is_sticky(self):
        rule = re.search(r"\.site-header\s*\{([^}]*)\}", self.css)
        self.assertIsNotNone(rule)
        self.assertIn("position: sticky", rule.group(1))
        self.assertRegex(self.css, r"scroll-margin-top")

    def test_container_uses_wide_screens(self):
        rule = re.search(r"\.container\s*\{([^}]*)\}", self.css).group(1)
        self.assertIn("max-width: 1280px", rule)
        self.assertIn("padding-inline: var(--gutter)", rule)
        self.assertRegex(self.css, r"--gutter:\s*clamp\(16px,\s*4vw,\s*48px\)")

    def test_running_text_stays_readable(self):
        rule = re.search(r"\.hero__lead\s*\{([^}]*)\}", self.css).group(1)
        self.assertRegex(rule, r"max-width:\s*\d+ch")

    def test_hero_title_grows_on_large_screens(self):
        rule = re.search(r"\.hero h1\s*\{([^}]*)\}", self.css).group(1)
        self.assertIn("4rem)", rule)

    def test_hero_art_on_brand_orange(self):
        rule = re.search(r"\.hero__art\s*\{([^}]*)\}", self.css).group(1)
        self.assertIn("background: var(--orange)", rule)

    def test_ease_out_token(self):
        self.assertIn("--ease-out: cubic-bezier(0.23, 1, 0.32, 1)", self.css)

    def test_player_fades_in(self):
        rules = re.findall(r"(?m)^\.chapter__player\s*\{([^}]*)\}", self.css)
        self.assertTrue(any("transition: opacity 200ms var(--ease-out)" in r for r in rules))
        self.assertRegex(self.css, r"@starting-style\s*\{\s*\.chapter__player\s*\{\s*opacity:\s*0;")

    def test_hero_sticker_boils_like_stop_motion(self):
        keyframes = re.search(r"@keyframes sticker-boil\s*\{(.*?)\}\s*\}", self.css, re.S)
        self.assertIsNotNone(keyframes)
        body = keyframes.group(1)
        self.assertNotIn("opacity", body)
        frames = re.findall(r"([\d.]+)%\s*\{\s*transform:\s*translate\((-?\d+)px,\s*(-?\d+)px\)\s*rotate\((-?[\d.]+)deg\)", body)
        frames.sort(key=lambda f: float(f[0]))
        poses = [f for f in frames if float(f[0]) < 100]
        rest = [f for f in frames if float(f[0]) == 100]
        self.assertEqual(len(poses), 4, "four held poses per cycle (an even count keeps the tilt alternating on loop)")
        for _, dx, dy, deg in poses:
            self.assertLessEqual(max(abs(int(dx)), abs(int(dy))), 2, "poses stay within 2px")
            self.assertLessEqual(abs(float(deg) + 4), 1, "tilt stays within 1deg of the resting -4deg")
        # Right (less negative than -4) and left (more negative) must alternate, including across the loop.
        sides = [float(deg) > -4 for _, _, _, deg in poses]
        for a, b in zip(sides, sides[1:] + sides[:1]):
            self.assertNotEqual(a, b, f"tilt must alternate right/left: {[p[3] for p in poses]}")
        self.assertEqual(rest[0][1:], ("0", "0", "-4"), "the final frame is the resting pose")

    def test_hero_sticker_boil_stops_before_five_seconds(self):
        img = re.search(r"(?m)^\.hero__art img\s*\{([^}]*)\}", self.css).group(1)
        anim = re.search(r"animation:\s*sticker-boil\s+(\d+)ms\s+steps\(1,\s*end\)\s+(\d+)\s+forwards;", img)
        # forwards keeps the finished animation alive (resting on the 100% pose = the resting pose) so that
        # getAnimations() still returns it and sticker.js can replay it.
        self.assertIsNotNone(anim, "held frames (steps), a finite iteration count and fill-mode forwards")
        duration_ms, iterations = int(anim.group(1)), int(anim.group(2))
        self.assertLess(duration_ms * iterations, 5000, "WCAG 2.2.2: auto-moving content must stop within 5s")
        self.assertIn("transform: rotate(-4deg)", img)
        self.assertNotIn("sticker-slap", self.css)

    def test_play_button_scales_on_hover(self):
        rule = re.search(r"(?m)^\.chapter__play\s*\{([^}]*)\}", self.css).group(1)
        self.assertIn("transition: transform 160ms var(--ease-out)", rule)
        self.assertRegex(self.css, r"\.chapter:hover \.chapter__play\s*\{[^}]*transform:\s*scale\(1\.08\)")

    def test_reduced_motion_removes_new_motion(self):
        block = re.search(r"@media\s*\(prefers-reduced-motion:\s*reduce\)\s*\{(.*?)\n\}", self.css, re.S).group(1)
        self.assertRegex(block, r"\.hero__art img\s*\{\s*animation:\s*none;")
        self.assertRegex(block, r"\.chapter__play\s*\{\s*transition:\s*none;")

    def test_reduced_motion_block_comes_last(self):
        # Same-specificity rules later in the file would override it, so it must follow every rule it disables.
        start = self.css.find("@media (prefers-reduced-motion: reduce)")
        for selector in (".btn {", ".hero__art img {", ".chapter__play {"):
            with self.subTest(selector=selector):
                base = re.search(r"(?m)^" + re.escape(selector), self.css)
                self.assertLess(base.start(), start, f"{selector} base rule must come before the reduced-motion block")

    def test_nav_is_prominent_on_desktop(self):
        nav = re.search(r"(?m)^\.nav\s*\{([^}]*)\}", self.css).group(1)
        self.assertIn("min-height: 76px", nav)
        logo = re.search(r"(?m)^\.nav__logo\s*\{([^}]*)\}", self.css).group(1)
        self.assertIn("width: 190px", logo)
        self.assertIn("height: 50px", logo)
        link = re.search(r"(?m)^\.nav__link\s*\{([^}]*)\}", self.css).group(1)
        self.assertIn("font-size: 1.25rem", link)
        self.assertIn("scroll-margin-top: 112px", self.css)

    def test_popup_card_puts_map_beside_info(self):
        card = re.search(r"(?m)^\.popup__card\s*\{([^}]*)\}", self.css).group(1)
        self.assertIn("display: grid", card)
        # Info gets 3/5 so the date keeps one line; the map gets 2/5.
        self.assertRegex(card, r"grid-template-columns:\s*minmax\(0,\s*3fr\)\s+minmax\(0,\s*2fr\)")
        stacked = re.search(r"@media \(max-width: 860px\)\s*\{\s*\.popup__card\s*\{([^}]*)\}", self.css)
        self.assertIsNotNone(stacked, "the map stacks under the info on narrow screens")
        self.assertIn("grid-template-columns: 1fr", stacked.group(1))

    def test_team_zigzags_instead_of_stairs(self):
        team = re.search(r"(?m)^\.team__list\s*\{([^}]*)\}", self.css).group(1)
        self.assertIn("align-items: start", team, "top-aligned, so photo height doesn't create a staircase")
        img = re.search(r"(?m)^\.member img\s*\{([^}]*)\}", self.css).group(1)
        self.assertIn("aspect-ratio: 6 / 7", img)
        self.assertIn("object-fit: cover", img)
        odd = re.search(r"(?m)^\.member:nth-child\(odd\)\s*\{([^}]*)\}", self.css)
        self.assertIsNotNone(odd, "odd members sit lower: down, up, down, up")
        self.assertIn("margin-top: 36px", odd.group(1))

    def test_team_sits_on_notebook_paper(self):
        team = re.search(r"(?m)^\.team\s*\{([^}]*)\}", self.css).group(1)
        self.assertIn("repeating-linear-gradient", team, "ruled lines")
        self.assertIn("var(--paper)", team)
        self.assertIn("padding-block: var(--space-l) var(--space-xl)", team, "content starts one ruled line higher")
        self.assertNotIn("border:", team, "paper, not a card: no border")
        self.assertNotIn("box-shadow", team)
        self.assertRegex(self.css, r"--paper:\s*#[0-9A-Fa-f]{6}")

    def test_team_intro_follows_the_ruled_lines(self):
        intro = re.search(r"(?m)^\.team__intro\s*\{([^}]*)\}", self.css).group(1)
        self.assertIn("line-height: 32px", intro, "one text line per ruled line")
        # Owner's call: fill the sheet. 75ch is about 97 real characters per line (1ch = width of "0"),
        # fine for a two-line text; narrow it again if the copy grows.
        self.assertIn("max-width: 75ch", intro)
        self.assertIn("font-size: 1.25rem", intro)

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
