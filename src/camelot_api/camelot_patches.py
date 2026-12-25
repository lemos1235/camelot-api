"""camelot 上游 bug 的运行时补丁。

camelot 2.2.0 ``split_text=True`` 时，若某文本行的纵向中点落在表格某一行内、
但横向与任何列都不重叠（``get_table_index`` 只发 warning 不跳过），
``_process_horizontal_cut`` 会执行 ``x_overlap[0]`` 触发 IndexError；
``_process_vertical_cut`` 的 ``y_overlap[0]`` 存在对称问题。

补丁在重叠为空时直接返回空切分结果——与原函数"找不到行/列时返回空"的
分支行为一致（该文本落在表格范围外，被丢弃），其余情况交给原函数处理。
"""

from __future__ import annotations

import camelot.utils as _cu

_PATCHED_ATTR = "_camelot_api_patched"


def _patch_horizontal(orig):
    def wrapper(table, textline, bbox):
        if not any(x[0] <= bbox[2] and bbox[0] <= x[1] for x in table.cols):
            return []
        return orig(table, textline, bbox)

    setattr(wrapper, _PATCHED_ATTR, True)
    return wrapper


def _patch_vertical(orig):
    def wrapper(table, textline, bbox):
        if not any(y[1] <= bbox[3] and bbox[1] <= y[0] for y in table.rows):
            return []
        return orig(table, textline, bbox)

    setattr(wrapper, _PATCHED_ATTR, True)
    return wrapper


def apply() -> None:
    """幂等地安装补丁；若上游函数已不存在（版本变化）则跳过。"""
    for name, factory in (
        ("_process_horizontal_cut", _patch_horizontal),
        ("_process_vertical_cut", _patch_vertical),
    ):
        orig = getattr(_cu, name, None)
        if orig is None or getattr(orig, _PATCHED_ATTR, False):
            continue
        setattr(_cu, name, factory(orig))
