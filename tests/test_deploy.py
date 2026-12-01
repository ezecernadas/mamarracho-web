import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class DeployWorkflowTest(unittest.TestCase):
    def test_every_asset_the_site_uses_is_published(self):
        workflow = (ROOT / ".github" / "workflows" / "pages.yml").read_text(encoding="utf-8")
        sources = (ROOT / "index.html").read_text(encoding="utf-8") + (ROOT / "styles.css").read_text(encoding="utf-8")
        used = set(re.findall(r"assets/[\w./-]+\.(?:svg|png|jpg|webp)", sources))
        self.assertTrue(used)
        for path in sorted(used):
            folder = path.rsplit("/", 1)[0]
            with self.subTest(asset=path):
                self.assertTrue(path in workflow or (folder != "assets" and f"cp -r {folder} " in workflow),
                                f"{path} is used by the site but pages.yml does not copy it")
                self.assertTrue((ROOT / path).exists(), f"{path} is referenced but missing")


if __name__ == "__main__":
    unittest.main()
