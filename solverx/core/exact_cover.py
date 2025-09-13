from __future__ import annotations

from collections.abc import Generator, Iterable, Sequence

from .dlx import DLX


def build_dlx_from_binary_rows(
    column_names: Sequence[str],
    rows: Iterable[tuple[int, list[int]]],
) -> DLX:
    """Build a DLX instance from (row_id, columns) where columns are indices with 1s.

    column_names: Names of columns; len = number of columns.
    rows: iterable of (row_id, [col_idx,...]) entries.
    """
    dlx = DLX(list(column_names))
    for row_id, cols in rows:
        dlx.append_row(row_id, cols)
    return dlx


def exact_cover_solutions(
    column_names: Sequence[str],
    rows: Iterable[tuple[int, list[int]]],
) -> Generator[list[int], None, None]:
    dlx = build_dlx_from_binary_rows(column_names, rows)
    yield from dlx.search()
