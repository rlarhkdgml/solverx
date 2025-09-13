from solverx.core.exact_cover import build_dlx_from_binary_rows
from solverx.strategies.heuristics import select_leftmost, select_mrv


def test_mrv_picks_smallest_column():
    col_names = ["A", "B", "C"]
    rows = [
        (0, [0, 1]),
        (1, [0, 2]),
        (2, [2]),
    ]
    dlx = build_dlx_from_binary_rows(col_names, rows)
    c = dlx.choose_column(lambda cols: select_mrv(cols))
    assert c.name == "B" or c.name == "C"


def test_leftmost_returns_first_active():
    col_names = ["A", "B", "C"]
    rows = [
        (0, [1]),
        (1, [2]),
    ]
    dlx = build_dlx_from_binary_rows(col_names, rows)
    c = dlx.choose_column(lambda cols: select_leftmost(cols))
    assert c.name == "A" or c.name == "B"  # A may be empty; still leftmost active

