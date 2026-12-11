import stat
import tempfile
import unittest
import zipfile
from pathlib import Path

from unzip import unzip


class UnzipTests(unittest.TestCase):
    def test_extracts_nested_files_and_empty_directories(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            archive = root / "archive.zip"
            with zipfile.ZipFile(archive, "w") as zipped:
                zipped.writestr("folder/file.txt", "hello")
                zipped.writestr("folder/empty/", "")

            unzip(archive, root / "output")

            self.assertEqual((root / "output/folder/file.txt").read_text(), "hello")
            self.assertTrue((root / "output/folder/empty").is_dir())

    def test_rejects_unsafe_paths_before_extracting_anything(self):
        for name in ("../escape.txt", "/absolute.txt", "C:/escape.txt", r"..\escape.txt"):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                archive = root / "archive.zip"
                with zipfile.ZipFile(archive, "w") as zipped:
                    zipped.writestr("safe.txt", "safe")
                    zipped.writestr(name, "unsafe")

                with self.assertRaises(ValueError):
                    unzip(archive, root / "output")
                self.assertFalse((root / "output/safe.txt").exists())

    def test_rejects_symlink_entries_and_existing_symlink_escape(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            archive = root / "archive.zip"
            link = zipfile.ZipInfo("link")
            link.create_system = 3
            link.external_attr = (stat.S_IFLNK | 0o777) << 16
            with zipfile.ZipFile(archive, "w") as zipped:
                zipped.writestr(link, "../outside")
            with self.assertRaises(ValueError):
                unzip(archive, root / "output")

            (root / "output").mkdir()
            (root / "outside").mkdir()
            (root / "output/link").symlink_to(root / "outside", target_is_directory=True)
            with zipfile.ZipFile(archive, "w") as zipped:
                zipped.writestr("link/escape.txt", "unsafe")
            with self.assertRaises(ValueError):
                unzip(archive, root / "output")
            self.assertFalse((root / "outside/escape.txt").exists())


if __name__ == "__main__":
    unittest.main()
