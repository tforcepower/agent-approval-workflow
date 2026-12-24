import unittest

from reports.export import export_csv


class Export(unittest.TestCase):
    def test_two_rows(self):
        self.assertEqual(export_csv([["name", "total"], ["Ann", 3]]), "name,total\nAnn,3\n")

    def test_a_comma_is_quoted(self):
        self.assertEqual(export_csv([["a,b"]]), '"a,b"\n')
