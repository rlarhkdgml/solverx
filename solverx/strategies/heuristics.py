from __future__ import annotations

from typing import Iterable

from solverx.core.dlx import Column


def select_mrv(columns: Iterable[Column]) -> Column:
    """Minimum remaining values: pick column with smallest size."""
    cols = list(columns)
    if not cols:
        raise ValueError("No active columns")
    return min(cols, key=lambda c: c.size)


def select_leftmost(columns: Iterable[Column]) -> Column:
    cols = list(columns)
    if not cols:
        raise ValueError("No active columns")
    return cols[0]

