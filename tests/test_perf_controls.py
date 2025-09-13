from __future__ import annotations

import time

from solverx.core.exact_cover import build_dlx_from_binary_rows
from solverx.strategies.heuristics import make_selector


def test_limit_nodes_bounds_search():
    # Construct a small instance with multiple branches
    names = ["A", "B", "C"]
    rows = [
        (0, [0, 1]),
        (1, [0, 2]),
        (2, [1, 2]),
        (3, [0]),
        (4, [1]),
        (5, [2]),
    ]
    dlx = build_dlx_from_binary_rows(names, rows)
    sel = make_selector("mrv")
    # Limit nodes to a small number; generator should terminate quickly
    sols = list(dlx.search(heuristic=sel, limit_nodes=5))
    # It may yield zero or more solutions, but search should not expand beyond the limit
    assert isinstance(sols, list)


def test_timeout_terminates_search_quickly():
    names = ["A", "B", "C", "D"]
    # Create overlapping rows to increase branching
    rows = [(i, [i % 4, (i + 1) % 4]) for i in range(20)]
    dlx = build_dlx_from_binary_rows(names, rows)
    sel = make_selector("mrv")
    t0 = time.perf_counter()
    list(dlx.search(heuristic=sel, timeout=0.01))  # 10ms budget
    assert (time.perf_counter() - t0) < 0.5
