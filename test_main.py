"""Tests for win-quick-search. Run: python -m unittest -v"""

import os
import tempfile
import unittest

import main


class ScanFolderTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = self.tmp.name
        os.makedirs(os.path.join(self.root, "docs"))
        os.makedirs(os.path.join(self.root, "node_modules", "pkg"))
        for rel in ("docs/report.txt", "docs/notes.md",
                    "node_modules/pkg/report.txt"):
            with open(os.path.join(self.root, rel), "w", encoding="utf-8") as fh:
                fh.write("budget line\n")

    def tearDown(self):
        self.tmp.cleanup()

    def names(self, records):
        return sorted(os.path.relpath(r["path"], self.root) for r in records)

    def test_scan_finds_nested_files(self):
        self.assertEqual(len(main.scan_folder(self.root)), 3)

    def test_exclude_skips_folder_by_name(self):
        records = main.scan_folder(self.root, exclude=["node_modules"])
        self.assertEqual(self.names(records),
                         [os.path.join("docs", "notes.md"),
                          os.path.join("docs", "report.txt")])

    def test_exclude_is_case_insensitive(self):
        records = main.scan_folder(self.root, exclude=["NODE_MODULES"])
        self.assertEqual(len(records), 2)

    def test_content_search_finds_line(self):
        path = os.path.join(self.root, "docs", "report.txt")
        self.assertEqual(list(main.search_content(path, "BUDGET")),
                         [(1, "budget line")])

    def test_parse_size(self):
        self.assertEqual(main.parse_size("10KB"), 10 * 1024)
        self.assertEqual(main.parse_size("5MB"), 5 * 1024 ** 2)
        self.assertEqual(main.parse_size("1024"), 1024)


if __name__ == "__main__":
    unittest.main()
