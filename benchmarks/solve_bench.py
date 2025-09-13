from __future__ import annotations

import statistics
import time

from solverx.problems.sudoku import parse_sudoku, solve_sudoku


PUZZLES = [
    # 50 puzzles (some repetitions for simplicity in this scaffold)
    "530070000\n600195000\n098000060\n800060003\n400803001\n700020006\n060000280\n000419005\n000080079",
    "005300000\n800000020\n070010500\n400005300\n010070006\n003200080\n060500009\n004000030\n000009700",
    "000260701\n680070090\n190004500\n820100040\n004602900\n050003028\n009300074\n040050036\n703018000",
    "000000907\n000420180\n000705026\n100904000\n050000040\n000507009\n920108000\n034059000\n507000000",
    "300200000\n000107000\n706030500\n070009080\n900020004\n010800050\n009040301\n000702000\n000008006",
] * 10  # 5 unique x 10 = 50


def main() -> None:
    times = []
    counts = []
    for s in PUZZLES:
        grid = parse_sudoku(s)
        t0 = time.perf_counter()
        sols = 0
        for _ in solve_sudoku(grid):
            sols += 1
        dt = (time.perf_counter() - t0) * 1000.0
        times.append(dt)
        counts.append(sols)
    print(f"n={len(PUZZLES)}")
    print(f"avg_ms={statistics.mean(times):.2f}")
    print(f"max_ms={max(times):.2f}")
    print(f"solutions_total={sum(counts)} (avg={statistics.mean(counts):.2f})")


if __name__ == "__main__":
    main()

