from __future__ import annotations

import unittest
from types import SimpleNamespace

import camelot.utils as cu

from camelot_api import camelot_patches


class CamelotPatchTests(unittest.TestCase):
    def setUp(self) -> None:
        camelot_patches.apply()

    def test_horizontal_cut_no_column_overlap_returns_empty(self) -> None:
        # 文本行纵向落在第 0 行内，但横向位于所有列右侧
        table = SimpleNamespace(cols=[(0, 50), (50, 100)], rows=[(100, 0)], cells=[[None, None]])
        textline = SimpleNamespace(_objs=[])
        self.assertEqual(cu._process_horizontal_cut(table, textline, (200, 10, 300, 20)), [])

    def test_vertical_cut_no_row_overlap_returns_empty(self) -> None:
        table = SimpleNamespace(cols=[(0, 100)], rows=[(100, 50), (50, 0)], cells=[[None], [None]])
        textline = SimpleNamespace(_objs=[])
        self.assertEqual(cu._process_vertical_cut(table, textline, (10, 200, 20, 300)), [])

    def test_apply_is_idempotent(self) -> None:
        before = cu._process_horizontal_cut
        camelot_patches.apply()
        self.assertIs(cu._process_horizontal_cut, before)


if __name__ == "__main__":
    unittest.main()
