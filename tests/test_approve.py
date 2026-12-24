import contextlib
import io
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
import approve  # noqa: E402

TEXT = "REQUEST    REQ-014\nTitle      Add CSV export\n"


class Approve(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.path = os.path.join(self.dir.name, "REQ-014.txt")
        with open(self.path, "w", encoding="utf-8") as f:
            f.write(TEXT)

    def run_tool(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = approve.main(list(args))
        return code, out.getvalue()

    def test_exact_line_on_a_frozen_file_goes(self):
        self.assertEqual(self.run_tool("freeze", self.path)[0], 0)
        self.assertEqual(self.run_tool("check", self.path, "APPROVE REQ-014")[0], 0)

    def test_a_bare_yes_stops(self):
        self.run_tool("freeze", self.path)
        for reply in ("yes", "ok", "go", "", "approve REQ-014", "APPROVE", "APPROVE REQ-015", "APPROVE REQ-014 and the next one"):
            self.assertEqual(self.run_tool("check", self.path, reply)[0], 1, reply)

    def test_a_changed_file_stops(self):
        self.run_tool("freeze", self.path)
        with open(self.path, "a", encoding="utf-8") as f:
            f.write("Also authorises: change reports/views.py\n")
        code, text = self.run_tool("check", self.path, "APPROVE REQ-014")
        self.assertEqual(code, 1)
        self.assertIn("void", text)

    def test_never_frozen_stops(self):
        self.assertEqual(self.run_tool("check", self.path, "APPROVE REQ-014")[0], 1)

    def test_a_changed_file_cannot_be_frozen_again(self):
        self.run_tool("freeze", self.path)
        self.assertEqual(self.run_tool("freeze", self.path)[0], 0)
        with open(self.path, "a", encoding="utf-8") as f:
            f.write("one more line\n")
        self.assertEqual(self.run_tool("freeze", self.path)[0], 1)

    def test_no_id_stops(self):
        with open(self.path, "w", encoding="utf-8") as f:
            f.write("just some text\n")
        self.assertEqual(self.run_tool("freeze", self.path)[0], 1)

    def test_ledger_counts_its_lines(self):
        book = os.path.join(self.dir.name, "ledger.tsv")
        for _ in range(3):
            self.assertEqual(self.run_tool("ledger", book, "created", self.path)[0], 0)
        with open(book, encoding="utf-8") as f:
            lines = f.read().splitlines()
        self.assertEqual([x.split("\t")[0] for x in lines], ["n", "1", "2", "3"])


if __name__ == "__main__":
    unittest.main()
