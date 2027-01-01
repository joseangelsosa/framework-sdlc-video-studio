from html.parser import HTMLParser
import json
from pathlib import Path
import tempfile
import unittest
from urllib.parse import unquote, urlsplit
from zipfile import ZipFile

from video_studio.project_files import read_archive

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"


class SiteLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attrs):
        self.links.extend(value for key, value in attrs
                          if key in ("href", "src", "data-image") and value)


class ProductSiteTests(unittest.TestCase):
    def test_static_links_exist(self):
        for page in SITE.glob("*.html"):
            parser = SiteLinks()
            parser.feed(page.read_text(encoding="utf-8"))
            for link in parser.links:
                url = urlsplit(link)
                if url.scheme or url.netloc or not url.path:
                    continue
                target = (page.parent / unquote(url.path)).resolve()
                self.assertTrue(target.is_relative_to(SITE), link)
                self.assertTrue(target.is_file(), link)

    def test_examples_open_as_real_projects(self):
        with tempfile.TemporaryDirectory() as folder:
            for name in ("atlas-mareas", "energia-solar"):
                path = SITE / "examples" / (name + ".zip")
                with ZipFile(path) as archive:
                    self.assertIsNone(archive.testzip())
                    data = json.loads(archive.read("project.json"))
                    self.assertEqual(len(data["project"]["scenes"]), 4)
                project, root, _ = read_archive(path, Path(folder))
                self.assertTrue(all((root / scene.image).is_file() and
                                    (root / scene.audio).is_file() for scene in project.scenes))

    def test_product_plan_covers_current_specs(self):
        plan = (ROOT / "docs/BITACORA-PRODUCTO.md").read_text(encoding="utf-8")
        for spec in (ROOT / "openspec/specs").glob("*/spec.md"):
            self.assertIn(spec.parent.name, plan)
