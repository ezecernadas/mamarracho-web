import unittest

from html_helpers import INDEX_PATH, parse, read_source


class PageStructureTest(unittest.TestCase):
    def setUp(self):
        self.source = read_source()
        self.root = parse(self.source)

    def tags(self, name):
        return self.root.find_all(lambda n: n.tag == name)

    def test_lang_and_meta(self):
        html = self.tags("html")[0]
        self.assertEqual(html.attrs.get("lang"), "es")
        metas = {m.attrs.get("name") for m in self.tags("meta")}
        self.assertIn("viewport", metas)
        self.assertIn("description", metas)
        self.assertIn("Mamarracho", self.tags("title")[0].text())

    def test_navbar_logo(self):
        nav = self.tags("nav")[0]
        logos = nav.find_all(lambda n: "Mamarracho!" in (n.attrs.get("aria-label"), n.attrs.get("alt")))
        self.assertTrue(logos, "navbar has no element labelled 'Mamarracho!'")
        css = (INDEX_PATH.parent / "styles.css").read_text(encoding="utf-8")
        self.assertIn("assets/logo-lettering.svg", self.source + css)

    def test_hero_sells_the_product(self):
        self.assertEqual(self.tags("h1")[0].text(), "Cookies que son un mamarracho.")
        lead = self.root.find_all(lambda n: "hero__lead" in n.classes)[0].text()
        self.assertEqual(lead, "Gordas, rellenas y hechas a mano. Las vendemos en pop ups por Buenos Aires, en tandas limitadas.")
        self.assertNotIn("serie", lead.lower(), "the hero is about the business; the series has its own section")

    def test_nav_section_links(self):
        nav = self.tags("nav")[0]
        hrefs = [a.attrs.get("href") for a in nav.find_all(lambda n: n.tag == "a")]
        self.assertEqual([h for h in hrefs if h.startswith("#")], ["#popup", "#serie", "#cookies"])
        for target in ("popup", "serie", "cookies"):
            self.assertIn(f'id="{target}"', self.source)

    def test_hero_uses_skate_monkey(self):
        hero = self.root.find_all(lambda n: "hero__art" in n.classes)[0]
        imgs = hero.find_all(lambda n: n.tag == "img")
        self.assertEqual(len(imgs), 1)
        img = imgs[0]
        self.assertEqual(img.attrs.get("src"), "assets/mono-skate-sticker.svg")
        self.assertEqual(img.attrs.get("alt"), "El mono de Mamarracho andando en skate")
        self.assertTrue(img.attrs.get("width") and img.attrs.get("height"))
        self.assertEqual(img.attrs.get("fetchpriority"), "high")

    def test_sticker_script_loaded(self):
        self.assertRegex(self.source, r'<script type="module" src="sticker\.js"></script>')

    def test_demo_is_not_indexed(self):
        robots = [m for m in self.tags("meta") if m.attrs.get("name") == "robots"]
        self.assertEqual(len(robots), 1)
        self.assertIn("noindex", robots[0].attrs.get("content", ""))

    def test_single_h1(self):
        h1s = self.tags("h1")
        self.assertEqual(len(h1s), 1)
        self.assertTrue(any("hero" in a.classes for a in h1s[0].ancestors()), "h1 must be inside .hero")

    def test_primary_cta(self):
        primaries = self.root.find_all(lambda n: "btn--primary" in n.classes)
        self.assertEqual(len(primaries), 1)
        self.assertEqual(primaries[0].text(), "Ver el próximo pop up")
        self.assertEqual(primaries[0].attrs.get("href"), "#popup")

    def test_external_links_safe(self):
        external = [a for a in self.tags("a") if (a.attrs.get("href") or "").startswith("http")]
        self.assertTrue(external, "expected at least one external link")
        for a in external:
            with self.subTest(href=a.attrs.get("href")):
                self.assertEqual(a.attrs.get("target"), "_blank")
                self.assertIn("noopener", (a.attrs.get("rel") or "").split())

    def test_images_have_alt(self):
        for img in self.tags("img"):
            with self.subTest(src=img.attrs.get("src")):
                self.assertIn("alt", img.attrs)
                if img.attrs["alt"] == "":
                    self.assertEqual(img.attrs.get("aria-hidden"), "true")

    def test_popup_section_exists(self):
        sections = self.root.find_all(lambda n: n.tag == "section" and n.attrs.get("id") == "popup")
        self.assertEqual(len(sections), 1)
        self.assertEqual(sections[0].attrs.get("aria-labelledby"), "popup-title")


if __name__ == "__main__":
    unittest.main()
