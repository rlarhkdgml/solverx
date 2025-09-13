from __future__ import annotations

import random
import textwrap
from typing import List

import hypothesis.strategies as st
from hypothesis import given, settings

from solverx.core.exact_cover import build_dlx_from_binary_rows
from solverx.problems.nonogram import line_placements
from solverx.problems.sudoku import format_sudoku, parse_sudoku, solve_sudoku


SOLVED = parse_sudoku(
    textwrap.dedent(
        """
        534678912
        672195348
        198342567
        859761423
        426853791
        713924856
        961537284
        287419635
        345286179
        """
    ).strip()
)


@given(st.integers(min_value=0, max_value=81))
@settings(deadline=None)
def test_sudoku_partial_givens_consistency(mask_count: int):
    # mask N cells in a valid grid; solution must respect givens
    grid = [row[:] for row in SOLVED]
    cells = [(r, c) for r in range(9) for c in range(9)]
    random.shuffle(cells)
    for r, c in cells[:mask_count]:
        grid[r][c] = 0
    sols = list(solve_sudoku(grid))
    assert sols
    sol = sols[0]
    for r in range(9):
        for c in range(9):
            if grid[r][c] != 0:
                assert sol[r][c] == grid[r][c]


@given(st.lists(st.lists(st.integers(min_value=0, max_value=9), min_size=9, max_size=9), min_size=9, max_size=9))
@settings(max_examples=50, deadline=None)
def test_sudoku_parse_format_roundtrip(grid: List[List[int]]):
    # sanitize to Sudoku chars
    s = "\n".join("".join(str(v % 10) for v in row) for row in grid)
    parsed = parse_sudoku(s)
    fmt = format_sudoku(parsed)
    parsed2 = parse_sudoku(fmt)
    assert parsed == parsed2


@given(
    st.integers(min_value=1, max_value=10),
    st.lists(st.integers(min_value=1, max_value=5), max_size=4),
)
@settings(deadline=None)
def test_nonogram_line_placements_valid(length: int, runs: List[int]):
    # discard impossible runs that cannot fit
    if runs:
        min_len = sum(runs) + (len(runs) - 1)
        if min_len > length:
            return
    outs = line_placements(length, runs)
    for line in outs:
        # Check blocks count
        blocks = []
        count = 0
        for v in line + [0]:
            if v == 1:
                count += 1
            elif count:
                blocks.append(count)
                count = 0
        assert blocks == runs or (not runs and sum(line) == 0)


def test_dlx_cover_uncover_property():
    names = ["A", "B", "C", "D"]
    rows = [(0, [0, 3]), (1, [1]), (2, [2, 3]), (3, [0, 2])]
    dlx = build_dlx_from_binary_rows(names, rows)
    before = [c.size for c in dlx.columns]
    c = dlx.choose_column()
    dlx.cover(c)
    dlx.uncover(c)
    after = [c.size for c in dlx.columns]
    assert before == after


def test_nonogram_empty_runs_all_zero():
    outs = line_placements(7, [])
    assert outs == [[0] * 7]


@given(
    st.integers(min_value=1, max_value=10),
    st.lists(st.integers(min_value=1, max_value=5), max_size=4),
)
@settings(deadline=None)
def test_nonogram_line_placements_ones_sum(length: int, runs: List[int]):
    if runs:
        min_len = sum(runs) + (len(runs) - 1)
        if min_len > length:
            return
    outs = line_placements(length, runs)
    for line in outs:
        assert sum(line) == sum(runs)


@given(st.integers(min_value=0, max_value=81))
@settings(deadline=None)
def test_sudoku_solution_is_valid(mask_count: int):
    grid = [row[:] for row in SOLVED]
    cells = [(r, c) for r in range(9) for c in range(9)]
    random.shuffle(cells)
    for r, c in cells[:mask_count]:
        grid[r][c] = 0
    sols = list(solve_sudoku(grid))
    assert sols
    sol = sols[0]
    # rows valid
    for r in range(9):
        assert sorted(sol[r]) == list(range(1, 10))
    # cols valid
    for c in range(9):
        assert sorted(sol[r][c] for r in range(9)) == list(range(1, 10))
    # boxes valid
    for br in range(3):
        for bc in range(3):
            block = [
                sol[r][c]
                for r in range(br * 3, br * 3 + 3)
                for c in range(bc * 3, bc * 3 + 3)
            ]
            assert sorted(block) == list(range(1, 10))
