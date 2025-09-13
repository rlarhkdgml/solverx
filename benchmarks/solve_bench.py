from __future__ import annotations

import json
import math
import os
import random
import statistics
import subprocess
import time
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path

from solverx.problems.nonogram import solve_nonogram
from solverx.problems.sudoku import parse_sudoku, solve_sudoku

SUDOKU_PUZZLES: list[str] = [
    # 5 unique Sudoku puzzles → repeat x10 = 50 cases (deterministic order)
    "530070000\n600195000\n098000060\n800060003\n400803001\n700020006\n060000280\n000419005\n000080079",
    "005300000\n800000020\n070010500\n400005300\n010070006\n003200080\n060500009\n004000030\n000009700",
    "000260701\n680070090\n190004500\n820100040\n004602900\n050003028\n009300074\n040050036\n703018000",
    "000000907\n000420180\n000705026\n100904000\n050000040\n000507009\n920108000\n034059000\n507000000",
    "300200000\n000107000\n706030500\n070009080\n900020004\n010800050\n009040301\n000702000\n000008006",
] * 10

# Two deterministic Nonogram datasets (10x10 patterns) similar to tests
NONOGRAM_CASES: list[tuple[Sequence[Sequence[int]], Sequence[Sequence[int]]]] = [
    (
        [[3], [1, 1], [3], [1, 1], [3], [1, 1], [3], [1, 1], [3], [1, 1]],
        [[5], [], [5], [], [5], [], [5], [], [5], []],
    ),
    (
        [[2], [2], [2], [2], [2], [2], [2], [2], [2], [2]],
        [[10]] + [[] for _ in range(9)],
    ),
]


def _p95(values: list[float]) -> float:
    if not values:
        return 0.0
    xs = sorted(values)
    # inclusive nearest-rank method
    rank = max(1, int(math.ceil(0.95 * len(xs))))
    return xs[rank - 1]


def _git_sha() -> str:
    env_sha = os.environ.get("GITHUB_SHA")
    if env_sha:
        return env_sha[:12]
    try:
        out = subprocess.check_output(  # noqa: S603
            ["git", "rev-parse", "--short=12", "HEAD"],
            stderr=subprocess.DEVNULL,
        )
        return out.decode().strip()
    except Exception:
        return "unknown"


def _now_ts() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def run_sudoku_bench() -> dict[str, object]:
    times: list[float] = []
    solved_total = 0
    for s in SUDOKU_PUZZLES:
        grid = parse_sudoku(s)
        t0 = time.perf_counter()
        sols = sum(1 for _ in solve_sudoku(grid))
        dt_ms = (time.perf_counter() - t0) * 1000.0
        times.append(dt_ms)
        solved_total += sols
    return {
        "dataset": "sudoku",
        "cases": len(SUDOKU_PUZZLES),
        "mean_ms": round(statistics.mean(times), 3) if times else 0.0,
        "p95_ms": round(_p95(times), 3) if times else 0.0,
        "solved": solved_total,
    }


def run_nonogram_bench() -> dict[str, object]:
    times: list[float] = []
    solved_total = 0
    for rows, cols in NONOGRAM_CASES:
        t0 = time.perf_counter()
        sols = sum(1 for _ in solve_nonogram(rows, cols))
        dt_ms = (time.perf_counter() - t0) * 1000.0
        times.append(dt_ms)
        solved_total += sols
    return {
        "dataset": "nonogram",
        "cases": len(NONOGRAM_CASES),
        "mean_ms": round(statistics.mean(times), 3) if times else 0.0,
        "p95_ms": round(_p95(times), 3) if times else 0.0,
        "solved": solved_total,
    }


def main() -> None:
    # Fixed seed to keep any stochastic heuristics deterministic in the future
    random.seed(42)

    # Compute results
    ts = _now_ts()
    sha = _git_sha()
    results_dir = Path(__file__).resolve().parent / "results"
    results_dir.mkdir(parents=True, exist_ok=True)

    date_tag = datetime.now(UTC).strftime("%Y%m%d")
    out_path = results_dir / f"bench-{date_tag}.jsonl"
    tmp_path = results_dir / f".bench-{date_tag}.jsonl.tmp"

    records = []
    for rec in (run_sudoku_bench(), run_nonogram_bench()):
        rec["timestamp"] = ts
        rec["git_sha"] = sha
        records.append(rec)

    # Atomic write
    with tmp_path.open("w", encoding="utf-8") as f:
        for rec in records:
            f.write(json.dumps(rec) + "\n")
    os.replace(tmp_path, out_path)

    # Also print a tiny summary to stdout
    print(f"bench written: {out_path}")
    for rec in records:
        print(json.dumps(rec))


if __name__ == "__main__":  # pragma: no cover
    main()
