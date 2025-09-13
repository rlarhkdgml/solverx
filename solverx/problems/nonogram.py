from __future__ import annotations

from dataclasses import dataclass
from typing import Generator, Iterable, List, Sequence, Tuple

from solverx.core.exact_cover import build_dlx_from_binary_rows
from solverx.core.dlx import DLX
from solverx.strategies.heuristics import select_mrv


Cell = Tuple[int, int]  # (r, c)


def line_placements(length: int, runs: Sequence[int]) -> List[List[int]]:
    """Generate all 0/1 line placements of given length matching run lengths.

    Returns list of lines where 1 indicates filled cell.
    """
    if not runs:
        return [[0] * length]

    res: List[List[int]] = []

    def rec(idx: int, start: int, line: List[int]) -> None:
        if idx == len(runs):
            # fill trailing zeros
            if len(line) < length:
                line.extend([0] * (length - len(line)))
            if len(line) == length:
                res.append(line.copy())
            return
        run = runs[idx]
        # place current run starting at positions start..(length - remaining)
        remaining_min = sum(runs[idx:]) + (len(runs) - idx - 1)  # spaces between runs
        for s in range(start, length - remaining_min + 1):
            # add zeros up to s
            while len(line) < s:
                line.append(0)
            # add run ones
            line.extend([1] * run)
            # add spacer zero if not last run
            if idx < len(runs) - 1:
                if len(line) < length:
                    line.append(0)
            rec(idx + 1, len(line), line)
            # backtrack
            # remove added elements
            del line[s:]

    rec(0, 0, [])
    return res


def build_nonogram_dlx(rows: Sequence[Sequence[int]], cols: Sequence[Sequence[int]]) -> Tuple[DLX, List[Tuple[str, int, int]]]:
    R = len(rows)
    C = len(cols)
    # Columns: one per cell (filled constraint), plus one per row-placement, one per col-placement
    col_names: List[str] = []
    for r in range(R):
        for c in range(C):
            col_names.append(f"X({r},{c})")  # cell filled coverage
    row_place_cols = []
    for r in range(R):
        name = f"RPL({r})"
        row_place_cols.append(len(col_names))
        col_names.append(name)
    col_place_cols = []
    for c in range(C):
        name = f"CPL({c})"
        col_place_cols.append(len(col_names))
        col_names.append(name)

    rows_data: List[Tuple[int, List[int]]] = []
    mapping: List[Tuple[str, int, int]] = []  # (kind, index, variant)
    row_id = 0

    # Row placements
    for r, runs in enumerate(rows):
        for vidx, line in enumerate(line_placements(C, runs)):
            cols_idx: List[int] = []
            # cover cells that are 1, and the row-placement column once
            for c, val in enumerate(line):
                if val == 1:
                    cols_idx.append(r * C + c)
            cols_idx.append(row_place_cols[r])
            rows_data.append((row_id, cols_idx))
            mapping.append(("R", r, vidx))
            row_id += 1

    # Column placements
    for c, runs in enumerate(cols):
        for vidx, line in enumerate(line_placements(R, runs)):
            cols_idx2: List[int] = []
            # cover cells that are 1, and the column-placement column once
            for r, val in enumerate(line):
                if val == 1:
                    cols_idx2.append(r * C + c)
            cols_idx2.append(col_place_cols[c])
            rows_data.append((row_id, cols_idx2))
            mapping.append(("C", c, vidx))
            row_id += 1

    dlx = build_dlx_from_binary_rows(col_names, rows_data)
    return dlx, mapping


def solve_nonogram(rows: Sequence[Sequence[int]], cols: Sequence[Sequence[int]]) -> Generator[List[List[int]], None, None]:
    R = len(rows)
    C = len(cols)
    dlx, _ = build_nonogram_dlx(rows, cols)
    for sol in dlx.search(heuristic=select_mrv):
        # reconstruct using the chosen row and column placements
        # approach: track cell coverage counts; a valid exact cover should imply consistency
        grid = [[0 for _ in range(C)] for _ in range(R)]
        for row_id in sol:
            # each selected row covers either a row-placement or col-placement; both cover cells with 1s
            # Walk the nodes isn't exposed; re-derive from our encoding for performance simplicity: not done.
            # Instead, rebuild from column names and row encodings is complex without exposing internals.
            # For simplicity, recompute coverage by regenerating mapping.
            pass
        # Instead of per-solution reconstruction above, recompute from constraints by intersecting row/col choices.
        # To keep implementation straightforward, we derive the grid from the exact cover set by replaying rows_data again.
        # Rebuild rows_data deterministically and fill grid for selected row_ids.
        # Note: This relies on the same enumeration order as build_nonogram_dlx.
        ridx = 0
        # Row placements
        for r, runs in enumerate(rows):
            for _vidx, line in enumerate(line_placements(C, runs)):
                if ridx in sol:
                    for c, val in enumerate(line):
                        if val == 1:
                            grid[r][c] = 1
                ridx += 1
        # Column placements
        for c, runs in enumerate(cols):
            for _vidx, line in enumerate(line_placements(R, runs)):
                if ridx in sol:
                    for r, val in enumerate(line):
                        if val == 1:
                            grid[r][c] = 1
                ridx += 1
        yield grid
