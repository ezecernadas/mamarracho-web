import unittest

from html_helpers import parse, read_source

TEAM = ["Sebi", "Julian", "Vitu", "Franqito"]


class TeamSectionTest(unittest.TestCase):
    def setUp(self):
        self.source = read_source()
        sections = parse(self.source).find_all(lambda n: n.tag == "section" and n.attrs.get("id") == "equipo")
        self.assertEqual(len(sections), 1, "missing section#equipo")
        self.section = sections[0]
        self.members = self.section.find_all(lambda n: "member" in n.classes)

    def test_team_order(self):
        names = [m.find_all(lambda n: "member__name" in n.classes)[0].text() for m in self.members]
        self.assertEqual(names, TEAM)

    def test_team_photos(self):
        for member, name in zip(self.members, TEAM):
            imgs = member.find_all(lambda n: n.tag == "img")
            with self.subTest(name=name):
                self.assertEqual(len(imgs), 1)
                img = imgs[0]
                self.assertEqual(img.attrs.get("src"), f"assets/team/{name.lower()}.jpg")
                self.assertEqual(img.attrs.get("alt"), name)
                self.assertTrue(img.attrs.get("width") and img.attrs.get("height"))

    def test_no_role_descriptions(self):
        self.assertEqual(self.section.find_all(lambda n: "member__role" in n.classes), [])

    def test_intro_sits_between_title_and_photos(self):
        intros = self.section.find_all(lambda n: n.tag == "p" and "team__intro" in n.classes)
        self.assertEqual(len(intros), 1)
        self.assertIn("cuatro amigos", intros[0].text())
        self.assertTrue(intros[0].text().startswith("Hacemos lo que otros no se atreven."), "the brand slogan lives here")
        title, intro, photos = (self.source.find(m) for m in ('id="equipo-title"', 'class="team__intro"', 'class="team__list"'))
        self.assertTrue(title < intro < photos)

    def test_only_franqito_links(self):
        links = self.section.find_all(lambda n: n.tag == "a")
        self.assertEqual([a.attrs.get("href") for a in links], ["https://www.youtube.com/@FranqitoM"])
        self.assertEqual(links[0].attrs.get("target"), "_blank")
        self.assertIn("noopener", links[0].attrs.get("rel", "").split())

    def test_team_after_series(self):
        self.assertLess(self.source.find('id="serie"'), self.source.find('id="equipo"'))


if __name__ == "__main__":
    unittest.main()
