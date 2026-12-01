import unittest

from html_helpers import INDEX_PATH, parse, read_source

FLAVORS = ["La Clásica", "Nutella", "Kinder", "Red Velvet", "Cookies and Cream"]


class CookiesAndHowItWorksTest(unittest.TestCase):
    def setUp(self):
        self.source = read_source()
        self.root = parse(self.source)

    def section(self, section_id):
        found = self.root.find_all(lambda n: n.tag == "section" and n.attrs.get("id") == section_id)
        self.assertEqual(len(found), 1, f"missing section#{section_id}")
        return found[0]

    def test_flavors_in_order(self):
        cards = self.section("cookies").find_all(lambda n: "flavor" in n.classes)
        names = [c.find_all(lambda n: n.tag == "h3")[0].text() for c in cards]
        self.assertEqual(names, FLAVORS)

    def test_each_flavor_has_its_own_sticker_drawing(self):
        slugs = ["clasica", "nutella", "kinder", "red-velvet", "cookies-and-cream"]
        cards = self.section("cookies").find_all(lambda n: "flavor" in n.classes)
        for card, slug in zip(cards, slugs):
            imgs = card.find_all(lambda n: n.tag == "img")
            with self.subTest(slug=slug):
                self.assertEqual(len(imgs), 1)
                self.assertEqual(imgs[0].attrs.get("src"), f"assets/cookies/{slug}.svg")
                self.assertEqual(imgs[0].attrs.get("alt"), "", "decorative: the name is right below")
                self.assertTrue((INDEX_PATH.parent / "assets" / "cookies" / f"{slug}.svg").exists())
                self.assertNotIn("box", card.classes, "stickers sit on the page, not inside cards")

    def test_flavor_descriptions_are_one_short_line(self):
        for card in self.section("cookies").find_all(lambda n: "flavor" in n.classes):
            text = card.find_all(lambda n: n.tag == "p")[0].text()
            with self.subTest(text=text):
                self.assertLessEqual(len(text), 34)

    def test_flavor_stickers(self):
        cards = self.section("cookies").find_all(lambda n: "flavor" in n.classes)
        stickers = {c.find_all(lambda n: n.tag == "h3")[0].text(): c.find_all(lambda n: "sticker" in n.classes)
                    for c in cards}
        self.assertEqual(stickers["Nutella"][0].text(), "la más pedida")
        self.assertEqual(stickers["Cookies and Cream"][0].text(), "¡nueva!")
        self.assertEqual(sum(len(v) for v in stickers.values()), 2)

    def test_flavors_change_and_baker_credit(self):
        text = self.section("cookies").text()
        self.assertIn("Los sabores cambian en cada pop up", text)
        self.assertIn("Vero", text)

    def test_how_it_works_steps(self):
        steps = self.section("como-funciona").find_all(lambda n: n.tag == "li" and "step" in n.classes)
        self.assertEqual(len(steps), 3)
        self.assertEqual(steps[0].text(), "1 Avisamos por Instagram dónde y cuándo es el próximo pop up.")
        self.assertIn("vení temprano", steps[2].text().lower())

    def test_goal_progress(self):
        section = self.section("como-funciona")
        meters = section.find_all(lambda n: n.tag == "progress")
        self.assertEqual(len(meters), 1)
        self.assertEqual(meters[0].attrs.get("max"), "10000")
        self.assertEqual(meters[0].attrs.get("value"), "270")
        self.assertIn("food truck", section.text())
        self.assertIn("<!-- GOAL:START -->", self.source)

    def test_section_order(self):
        order = ['id="popup"', 'id="serie"', 'id="equipo"', 'id="cookies"', 'id="como-funciona"']
        positions = [self.source.find(s) for s in order]
        self.assertEqual(positions, sorted(positions))
        self.assertNotIn(-1, positions)


if __name__ == "__main__":
    unittest.main()
