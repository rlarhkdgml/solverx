from __future__ import annotations

import random
from collections.abc import Iterator, Sequence

from solverx.core.dlx import DLX
from solverx.core.exact_cover import build_dlx_from_binary_rows
from solverx.strategies.heuristics import make_selector

# Sudoku grid dimension
N = 9
BOX = 3


def sudoku_column_names() -> list[str]:
    names: list[str] = []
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


def row_indices(r: int, c: int, d: int) -> list[int]:
    # map candidate (r,c,d) to columns
    cell = r * N + c
    rowd = N * N + r * N + (d - 1)
    cold = N * N + N * N + c * N + (d - 1)
    box = N * N + N * N + N * N + ((r // BOX) * BOX + (c // BOX)) * N + (d - 1)
    return [cell, rowd, cold, box]


def build_sudoku_dlx(given_grid: Sequence[Sequence[int]]) -> tuple[DLX, list[tuple[int, int, int]]]:
    """Build DLX for Sudoku from a 9x9 grid with 0 for blanks.

    Returns the DLX and a mapping from row_id to (r,c,d).
    """
    col_names = sudoku_column_names()
    mapping: list[tuple[int, int, int]] = []
    rows: list[tuple[int, list[int]]] = []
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


def solve_sudoku(
    grid: Sequence[Sequence[int]],
    *,
    heuristic: str | None = None,
    seed: int | None = None,
    limit_nodes: int | None = None,
    timeout: float | None = None,
) -> Iterator[list[list[int]]]:
    dlx, mapping = build_sudoku_dlx(grid)
    idx_to_rcd = mapping

    # Build heuristic selector
    mode = (heuristic or "mrv").lower()
    rng = random.Random(seed) if seed is not None else None  # noqa: S311 (non-crypto PRNG OK)
    selector = make_selector(mode, rng=rng)

    for sol in dlx.search(heuristic=selector, limit_nodes=limit_nodes, timeout=timeout):
        # reconstruct Sudoku board
        board = [[0 for _ in range(N)] for _ in range(N)]
        for row_id in sol:
            r, c, d = idx_to_rcd[row_id]
            board[r][c] = d
        yield board


def parse_sudoku(text: str) -> list[list[int]]:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    if len(lines) != N:
        raise ValueError(f"Sudoku input must have {N} non-empty lines")
    grid: list[list[int]] = []
    for line in lines:
        if len(line) != N:
            raise ValueError(f"Each Sudoku line must have {N} characters")
        row: list[int] = []
        for ch in line:
            if ch in ".0":
                row.append(0)
            elif ch.isdigit() and ch != "0":
                row.append(int(ch))
            else:
                raise ValueError(f"Invalid Sudoku character: {ch!r}")
        grid.append(row)
    return grid


def format_sudoku(grid: Sequence[Sequence[int]]) -> str:
    return "\n".join("".join(str(v) if v != 0 else "." for v in row) for row in grid)
