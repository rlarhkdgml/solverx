from __future__ import annotations

from typing import Iterable, List, Sequence, Tuple

from .dlx import DLX


def build_dlx_from_binary_rows(column_names: Sequence[str], rows: Iterable[Tuple[int, List[int]]]) -> DLX:
    """Build a DLX instance from (row_id, columns) where columns are indices with 1s.

    column_names: Names of columns; len = number of columns.
    rows: iterable of (row_id, [col_idx,...]) entries.
    """
    dlx = DLX(list(column_names))
    for row_id, cols in rows:
        dlx.append_row(row_id, cols)
    return dlx


def exact_cover_solutions(column_names: Sequence[str], rows: Iterable[Tuple[int, List[int]]]):
    dlx = build_dlx_from_binary_rows(column_names, rows)
    yield from dlx.search()

