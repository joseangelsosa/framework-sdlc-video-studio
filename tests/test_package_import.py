import base64
from io import BytesIO
import json
from pathlib import Path
import stat
import tempfile
import unittest
from zipfile import ZipFile, ZipInfo

from video_studio.content import example, prompt
from video_studio.package_import import create_from_package, read_package
from video_studio.project import Project

PNG = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jRZkAAAAASUVORK5CYII=")


def package(contract=None, extra=(), prefix="", omit=()):
    contract = example() if contract is None else contract
    data = BytesIO()
    with ZipFile(data, "w") as archive:
        archive.writestr(prefix + "AIDT_Video.json", json.dumps(contract))
        for block in contract["blocks"]:
            if block["image"] not in omit:
                archive.writestr(prefix + block["image"], PNG)
        for name, value in extra:
            archive.writestr(name, value)
    return data.getvalue()


class PackageTests(unittest.TestCase):
    def test_create_and_preserve_existing(self):
        data = package(prefix="proyecto/")
        with tempfile.TemporaryDirectory() as root:
            first, a = create_from_package(data, root)
            second, b = create_from_package(data, root)
            self.assertNotEqual(a, b)
            self.assertEqual(len(Project.load(a).scenes), 4)
            self.assertTrue((a / first.scenes[0].image).is_file())
            self.assertEqual(second.scenes[1].script, first.scenes[1].script)
            self.assertEqual(first.clips[1].start, first.clips[0].end)
        self.assertIn("ZIP", prompt())

    def test_missing_image_and_multiple_contracts(self):
        for data in (package(omit=("B002.png",)), package(extra=(("other.json", "{}"),))):
            with tempfile.TemporaryDirectory() as root:
                with self.assertRaises(ValueError):
                    create_from_package(data, Path(root) / "projects")
                self.assertFalse((Path(root) / "projects").exists())

    def test_unsafe_entries(self):
        link = ZipInfo("link")
        link.create_system = 3
        link.external_attr = (stat.S_IFLNK | 0o777) << 16
        for entry in (("../outside", b"x"), ("/absolute", b"x"), ("C:\\bad", b"x"), (link, b"target")):
            with self.subTest(entry=entry[0]):
                with self.assertRaises(ValueError):
                    read_package(package(extra=(entry,)))

    def test_invalid_contract_and_image(self):
        contract = example()
        contract["blocks"][1]["id"] = contract["blocks"][0]["id"]
        with self.assertRaises(ValueError):
            read_package(package(contract))
        with self.assertRaises(ValueError):
            read_package(b"not a zip")
        data = BytesIO()
        with ZipFile(data, "w") as archive:
            archive.writestr("content.json", json.dumps(example()))
            archive.writestr("INICIO.png", PNG)
            archive.writestr("B001.png", b"invalid")
            archive.writestr("B002.png", PNG)
            archive.writestr("FIN.png", PNG)
        with self.assertRaisesRegex(ValueError, "formato"):
            read_package(data.getvalue())
