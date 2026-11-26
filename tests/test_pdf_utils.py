import unittest

from exports.pdf.utils import calc_column_width


class TestColWidth(unittest.TestCase):
    col_widths = [5, 2, 3, 5, 4, 1]

    def test_shrink_col_width(self):
        total_width = 15
        expected = [3, 2, 3, 3, 3, 1]
        shrunk_cols = calc_column_width(total_width, self.col_widths)
        self.assertEqual(shrunk_cols, expected)

    def test_no_shrink_col_width(self):
        total_width = 20
        shrunk_cols = calc_column_width(total_width, self.col_widths)
        self.assertEqual(shrunk_cols, self.col_widths)