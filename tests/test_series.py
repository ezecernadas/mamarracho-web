import re
import unittest
from pathlib import Path

from html_helpers import parse, read_source

DOC = Path(__file__).resolve().parent.parent / "docs" / "series-videos.md"


def expected_videos():
    rows = re.findall(r"^\|\s*(\d+)\s*\|\s*(.+?)\s*\|\s*`([\w-]{11})`\s*\|$", DOC.read_text(encoding="utf-8"), re.M)
    return [(title, vid) for _, title, vid in rows]


class SeriesSectionTest(unittest.TestCase):
    def setUp(self):
        self.source = read_source()
        root = parse(self.source)
        sections = root.find_all(lambda n: n.tag == "section" and n.attrs.get("id") == "serie")
        self.assertEqual(len(sections), 1, "missing section#serie")
        self.section = sections[0]
        self.chapters = self.section.find_all(lambda n: "chapter" in n.classes and n.tag == "a")
        self.videos = expected_videos()

    def test_series_order(self):
        self.assertEqual(len(self.videos), 6)
        self.assertEqual([c.attrs.get("data-video-id") for c in self.chapters], [v for _, v in self.videos])

    def test_chapters_link_out_safely(self):
        for chapter, (_, vid) in zip(self.chapters, self.videos):
            with self.subTest(vid=vid):
                self.assertEqual(chapter.attrs.get("href"), f"https://www.youtube.com/watch?v={vid}")
                self.assertEqual(chapter.attrs.get("target"), "_blank")
                self.assertIn("noopener", chapter.attrs.get("rel", "").split())

    def test_chapter_labels(self):
        texts = [c.text() for c in self.chapters]
        for i, text in enumerate(texts, start=1):
            self.assertIn(f"Cap. {i}", text)
        stickers = [i for i, t in enumerate(texts) if "¡nuevo!" in t]
        self.assertEqual(stickers, [len(texts) - 1])

    def test_chapter_thumbnails(self):
        for chapter, (title, vid) in zip(self.chapters, self.videos):
            imgs = chapter.find_all(lambda n: n.tag == "img")
            with self.subTest(vid=vid):
                self.assertEqual(len(imgs), 1)
                self.assertEqual(imgs[0].attrs.get("src"), f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg")
                self.assertEqual(imgs[0].attrs.get("loading"), "lazy")
                self.assertIn(title, chapter.text())

    def test_channel_link(self):
        links = self.section.find_all(lambda n: n.tag == "a" and n.attrs.get("href") == "https://www.youtube.com/@FranquiTWO")
        self.assertEqual(len(links), 1)

    def test_series_script_deferred(self):
        self.assertRegex(self.source, r'<script type="module" src="series\.js"></script>')

    def test_series_after_popup(self):
        self.assertLess(self.source.find('id="popup"'), self.source.find('id="serie"'))


if __name__ == "__main__":
    unittest.main()
