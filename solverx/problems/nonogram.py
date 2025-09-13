from __future__ import annotations

import random
import time
from collections.abc import Generator, Sequence
from functools import cache

from solverx.core.dlx import DLX
from solverx.core.exact_cover import build_dlx_from_binary_rows

Cell = tuple[int, int]  # (r, c)


def line_placements(length: int, runs: Sequence[int]) -> list[list[int]]:
    """
    모든 합법적 0/1 라인 배치를 생성한다.
    - 각 run은 연속된 1들의 블록
    - 인접 run 사이에는 최소 1개의 0 (>=1)
    - 시작/끝의 0은 임의 길이 허용
    """

    @cache
    def rec(rem: int, spec: tuple[int, ...]) -> tuple[tuple[int, ...], ...]:
        if not spec:
            return (tuple([0] * rem),)
        first, *rest = spec
        rest_t = tuple(rest)
        # 남은 run들이 차지할 최소 길이(1들 + run 사이 최소 0들)
        min_rem = (sum(rest_t) + max(0, len(rest_t) - 1)) if rest_t else 0
        sep_len = 1 if rest_t else 0  # 현재 run 뒤에 들어갈 최소 구분 0
        max_start = rem - (first + sep_len + min_rem)
        out: list[tuple[int, ...]] = []
        for s in range(0, max_start + 1):
            left = (0,) * s
            ones = (1,) * first
            sep = (0,) * sep_len
            for tail in rec(rem - (s + first + sep_len), rest_t):
                out.append(left + ones + sep + tail)
        return tuple(out)

    return [list(t) for t in rec(length, tuple(runs))]


# Legacy DLX builder (kept for API completeness; not used by solver below)


def build_nonogram_dlx(
    rows: Sequence[Sequence[int]],
    cols: Sequence[Sequence[int]],
) -> tuple[DLX, list[tuple[str, int, int]]]:
    r_count = len(rows)
    c_count = len(cols)
    col_names: list[str] = []
    for r in range(r_count):
        for c in range(c_count):
            col_names.append(f"X({r},{c})")
    row_place_cols: list[int] = []
    for r in range(r_count):
        row_place_cols.append(len(col_names))
        col_names.append(f"RPL({r})")
    col_place_cols: list[int] = []
    for c in range(c_count):
        col_place_cols.append(len(col_names))
        col_names.append(f"CPL({c})")

    rows_data: list[tuple[int, list[int]]] = []
    mapping: list[tuple[str, int, int]] = []
    row_id = 0

    for r, runs in enumerate(rows):
        for vidx, line in enumerate(line_placements(c_count, runs)):
            cols_idx: list[int] = [r * c_count + c for c, v in enumerate(line) if v == 1]
            cols_idx.append(row_place_cols[r])
            rows_data.append((row_id, cols_idx))
            mapping.append(("R", r, vidx))
            row_id += 1

    for c, runs in enumerate(cols):
        for vidx, line in enumerate(line_placements(r_count, runs)):
            cols_idx2: list[int] = [r * c_count + c for r, v in enumerate(line) if v == 1]
            cols_idx2.append(col_place_cols[c])
            rows_data.append((row_id, cols_idx2))
            mapping.append(("C", c, vidx))
            row_id += 1

    dlx = build_dlx_from_binary_rows(col_names, rows_data)
    return dlx, mapping


# Backtracking solver consistent with row/col runs (preferred)


def solve_nonogram(
    rows: Sequence[Sequence[int]],
    cols: Sequence[Sequence[int]],
    *,
    heuristic: str | None = None,  # unused, reserved for parity with Sudoku CLI
    seed: int | None = None,  # unused tie-breaker hook
    limit_nodes: int | None = None,  # max explored nodes
    timeout: float | None = None,  # seconds budget
) -> Generator[list[list[int]], None, None]:
    r_count = len(rows)
    c_count = len(cols)

    row_opts: list[list[list[int]]] = [line_placements(c_count, r) for r in rows]
    col_opts: list[list[list[int]]] = [line_placements(r_count, c) for c in cols]

    if seed is not None:
        rng = random.Random(seed)  # noqa: S311 (non-crypto PRNG for tie-breaking)
        for opts in row_opts:
            rng.shuffle(opts)

    grid: list[list[int]] = [[0 for _ in range(c_count)] for _ in range(r_count)]
    explored = 0
    t0 = time.perf_counter() if timeout is not None else 0.0

    def prefix_ok(col: int, upto_row: int) -> bool:
        prefix = [grid[r][col] for r in range(upto_row + 1)]
        for cand in col_opts[col]:
            if cand[: upto_row + 1] == prefix:
                return True
        return False

    def col_full_ok(col: int) -> bool:
        column = [grid[r][col] for r in range(r_count)]
        return any(cand == column for cand in col_opts[col])

    def dfs(r: int) -> Generator[list[list[int]], None, None]:
        nonlocal explored
        if timeout is not None and (time.perf_counter() - t0) >= timeout:
            return
        if limit_nodes is not None and explored >= limit_nodes:
            return
        if r == r_count:
            # verify columns
            if all(col_full_ok(c) for c in range(c_count)):
                yield [row[:] for row in grid]
            return
        for line in row_opts[r]:
            explored += 1
            grid[r] = line[:]  # assign
            # prefix prune
            ok = True
            for c in range(c_count):
                if not prefix_ok(c, r):
                    ok = False
                    break
            if ok:
                yield from dfs(r + 1)
        # reset not necessary as we overwrite on next assignment

    yield from dfs(0)
