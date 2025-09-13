from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Iterator, List, Optional, Sequence, Tuple

from solverx.core.exact_cover import build_dlx_from_binary_rows
from solverx.core.dlx import DLX
from solverx.strategies.heuristics import select_mrv


N = 9
BOX = 3


def sudoku_column_names() -> List[str]:
    names: List[str] = []
    # 4 constraint groups: cell, row, col, box
    # cell (r,c)
    for r in range(N):
        for c in range(N):
            names.append(f"C({r},{c})")
    # row-digit (r,d)
    for r in range(N):
        for d in range(1, N + 1):
            names.append(f"R({r},{d})")
    # col-digit (c,d)
    for c in range(N):
        for d in range(1, N + 1):
            names.append(f"K({c},{d})")
    # box-digit (b,d)
    for br in range(BOX):
        for bc in range(BOX):
            b = br * BOX + bc
            for d in range(1, N + 1):
                names.append(f"B({b},{d})")
    return names


def row_indices(r: int, c: int, d: int) -> List[int]:
    # map candidate (r,c,d) to columns
    cell = r * N + c
    rowd = N * N + r * N + (d - 1)
    cold = N * N + N * N + c * N + (d - 1)
    box = N * N + N * N + N * N + ((r // BOX) * BOX + (c // BOX)) * N + (d - 1)
    return [cell, rowd, cold, box]


def build_sudoku_dlx(given_grid: Sequence[Sequence[int]]) -> Tuple[DLX, List[Tuple[int, int, int]]]:
    """Build DLX for Sudoku from a 9x9 grid with 0 for blanks.

    Returns the DLX and a mapping from row_id to (r,c,d).
    """
    col_names = sudoku_column_names()
    mapping: List[Tuple[int, int, int]] = []
    rows: List[Tuple[int, List[int]]] = []
    row_id = 0
    for r in range(N):
        for c in range(N):
            if given_grid[r][c] != 0:
                d = given_grid[r][c]
                mapping.append((r, c, d))
                rows.append((row_id, row_indices(r, c, d)))
                row_id += 1
            else:
                for d in range(1, N + 1):
                    mapping.append((r, c, d))
                    rows.append((row_id, row_indices(r, c, d)))
                    row_id += 1
    dlx = build_dlx_from_binary_rows(col_names, rows)
    return dlx, mapping


def solve_sudoku(grid: Sequence[Sequence[int]]) -> Iterator[List[List[int]]]:
    dlx, mapping = build_sudoku_dlx(grid)
    idx_to_rcd = mapping

    for sol in dlx.search(heuristic=select_mrv):
        # reconstruct Sudoku board
        board = [[0 for _ in range(N)] for _ in range(N)]
        for row_id in sol:
            r, c, d = idx_to_rcd[row_id]
            board[r][c] = d
        yield board


def parse_sudoku(text: str) -> List[List[int]]:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    if len(lines) != 9:
        raise ValueError("Sudoku input must have 9 non-empty lines")
    grid: List[List[int]] = []
    for line in lines:
        if len(line) != 9:
            raise ValueError("Each Sudoku line must have 9 characters")
        row: List[int] = []
        for ch in line:
            if ch in ".0":
                row.append(0)
            elif ch.isdigit() and ch != "0":
                row.append(int(ch))
            else:
                raise ValueError("Invalid Sudoku character: %r" % ch)
        grid.append(row)
    return grid


def format_sudoku(grid: Sequence[Sequence[int]]) -> str:
    return "\n".join("".join(str(v) if v != 0 else "." for v in row) for row in grid)
