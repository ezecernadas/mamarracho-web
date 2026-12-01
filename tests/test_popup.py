import re
import unittest

from html_helpers import parse, read_source

START, END = "<!-- POPUP:START -->", "<!-- POPUP:END -->"
EMPTY_STATE = "Pronto anunciamos el próximo. Seguinos en Instagram."
MAPS_PREFIX = "https://www.google.com/maps/search/?api=1&query="


class PopupSectionTest(unittest.TestCase):
    def setUp(self):
        self.source = read_source()

    def block(self) -> str:
        start, end = self.source.find(START), self.source.find(END)
        self.assertNotEqual(start, -1, "missing POPUP:START marker")
        self.assertNotEqual(end, -1, "missing POPUP:END marker")
        return self.source[start + len(START):end]

    def test_popup_markers(self):
        section_start = self.source.find('id="popup"')
        section_end = self.source.find("</section>", section_start)
        start, end = self.source.find(START), self.source.find(END)
        self.assertTrue(section_start < start < end < section_end, "markers must sit inside #popup, START before END")

    def test_popup_content(self):
        root = parse(self.block())
        times = root.find_all(lambda n: n.tag == "time")
        self.assertEqual(len(times), 1)
        self.assertEqual(times[0].attrs.get("datetime"), "2026-12-06T15:00")
        self.assertIn("06/12", times[0].text())
        self.assertIn("15:00", times[0].text())
        text = root.text()
        self.assertIn("Punto de Partida", text)
        self.assertIn("Av. Nazca 2893", text)
        self.assertIn("reserva", text.lower())
        self.assertIn("cookie + bebida", text)
        links = root.find_all(lambda n: n.tag == "a" and n.text() == "Cómo llegar")
        self.assertEqual(len(links), 1)
        self.assertTrue(links[0].attrs.get("href", "").startswith(MAPS_PREFIX))
        self.assertIn("Nazca+2893", links[0].attrs["href"])

    def test_popup_card_mentions_instagram_once(self):
        card = re.sub(r"<!--.*?-->", "", self.block(), flags=re.S)
        self.assertEqual(card.count("Instagram"), 1, "one Instagram button, no repeated note")

    def test_popup_map(self):
        card = re.sub(r"<!--.*?-->", "", self.block(), flags=re.S)
        root = parse(card)
        frames = root.find_all(lambda n: n.tag == "iframe")
        self.assertEqual(len(frames), 1, "one map in the pop up card")
        frame = frames[0]
        self.assertEqual(frame.attrs.get("src"), "https://www.google.com/maps?q=Av.+Nazca+2893,+CABA&hl=es&output=embed")
        self.assertEqual(frame.attrs.get("loading"), "lazy", "the map is heavy: only load it near the viewport")
        self.assertIn("Nazca 2893", frame.attrs.get("title", ""))
        self.assertEqual(frame.attrs.get("referrerpolicy"), "no-referrer-when-downgrade")
        self.assertTrue(any("popup__map" in a.classes for a in frame.ancestors()))

    def test_popup_empty_state_commented(self):
        block = self.block()
        self.assertIn(EMPTY_STATE, block)
        without_comments = re.sub(r"<!--.*?-->", "", block, flags=re.S)
        self.assertNotIn(EMPTY_STATE, without_comments)


if __name__ == "__main__":
    unittest.main()
