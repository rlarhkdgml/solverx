from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import List

from solverx.problems.sudoku import format_sudoku, parse_sudoku, solve_sudoku
from solverx.problems.nonogram import solve_nonogram


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="solverx", description="Algorithm X + DLX puzzle solver")
    parser.add_argument("path", type=str, help="Input file path")
    parser.add_argument("-t", "--type", choices=["sudoku", "nonogram"], required=True)
    parser.add_argument("-n", "--max", type=int, default=1, help="Maximum solutions to print")
    args = parser.parse_args(argv)

    p = Path(args.path)
    if not p.exists():
        print(f"File not found: {p}", file=sys.stderr)
        return 2

    if args.type == "sudoku":
        grid = parse_sudoku(p.read_text())
        count = 0
        for sol in solve_sudoku(grid):
            print(format_sudoku(sol))
            print()
            count += 1
            if count >= args.max:
                break
        print(f"solutions: {count}")
        return 0

    if args.type == "nonogram":
        data = json.loads(p.read_text())
        rows = data["rows"]
        cols = data["cols"]
        count = 0
        for sol in solve_nonogram(rows, cols):
            for r in sol:
                print("".join("#" if v else "." for v in r))
            print()
            count += 1
            if count >= args.max:
                break
        print(f"solutions: {count}")
        return 0

    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())

