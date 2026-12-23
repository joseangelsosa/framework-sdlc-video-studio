import json
from pathlib import Path
import tempfile
import unittest

from tools import check_help_updates as updates


class HelpUpdatesTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.catalog = Path(self.temp.name) / "topics.json"
        self.baseline = Path(self.temp.name) / "baseline.json"
        self.catalog.write_text(json.dumps([{"id": "timeline", "body": "Antes"}]))
        updates.snapshot(self.catalog, self.baseline)

    def test_requires_declared_topics_to_change(self):
        self.assertEqual(updates.check(self.catalog, self.baseline, ["timeline"]), ["timeline"])
        self.catalog.write_text(json.dumps([{"id": "timeline", "body": "Después"},
                                            {"id": "new", "body": "Nuevo"}]))
        self.assertEqual(updates.check(self.catalog, self.baseline, ["timeline", "new"]), [])
        self.assertEqual(updates.check(self.catalog, self.baseline, ["missing"]), ["missing"])

    def test_snapshot_cannot_be_overwritten(self):
        with self.assertRaises(FileExistsError):
            updates.snapshot(self.catalog, self.baseline)
        with self.assertRaises(ValueError):
            updates.check(self.catalog, self.baseline, [])

    def test_duplicate_ids_are_rejected(self):
        self.catalog.write_text(json.dumps([{"id": "x"}, {"id": "x"}]))
        with self.assertRaises(ValueError):
            updates.check(self.catalog, self.baseline, ["x"])
