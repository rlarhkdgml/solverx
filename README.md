solverx — Universal Puzzle Solver (Algorithm X + DLX)

solverx implements Donald Knuth’s Algorithm X with Dancing Links (DLX) in Python 3.11.
It provides a reusable Exact Cover core, pluggable heuristics, and mappers for puzzles
like Sudoku and Nonogram. Includes a CLI, tests (pytest + hypothesis), and benchmarks.

Quick start
- Install: Python 3.11+
- Run CLI (Sudoku): `python -m solverx -t sudoku path/to/puzzle.txt`
- Run CLI (Nonogram): `python -m solverx -t nonogram path/to/puzzle.json`
- Tests: `pytest -q`
- Benchmarks: `python benchmarks/solve_bench.py`

Input formats
- Sudoku: Text with 9 lines of 9 chars. Digits 1-9 or 0/. for blanks.
- Nonogram: JSON with keys `rows` and `cols`, each a list of run lengths (e.g., [[3],[1,1],...]).

Project layout
- solverx/core: Exact Cover and DLX implementation
- solverx/strategies: Heuristics (e.g., MRV column selection)
- solverx/problems: Sudoku and Nonogram mappers
- solverx/cli: CLI entry for `python -m solverx`
- tests: Unit and property-based tests
- benchmarks: Performance script for 50 Sudoku samples

License
- MIT (add a LICENSE file if needed)

