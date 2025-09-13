Design: Algorithm X + Dancing Links (DLX)

Scope
- A reusable Exact Cover framework with DLX search.
- Mappers for Sudoku (9x9) and Nonogram (~10x10 examples).
- Heuristics interface with MRV-style column selection.

Algorithm overview
- Exact Cover: Given a binary matrix M, select a set of rows such that each column is covered exactly once.
- Algorithm X: Backtracking search that picks a column, chooses a row that covers it, and recursively eliminates conflicts.
- DLX: Linked sparse representation enabling O(1) cover/uncover of rows/columns, drastically reducing overhead.

Core structures
- Column: header node with size (active 1s), bidirectional links to columns and to nodes in its column.
- Node: cell node with 4-way links (L,R,U,D) and pointer to its column; belongs to a row.
- Cover/Uncover: Remove/restore a column and all rows that contain 1s in it by splicing doubly linked lists.

Heuristics
- MRV (minimum remaining values): choose the active column with the smallest size to minimize branching.
- Tie-breaking: leftmost or stable ID; pluggable via strategy interface.

Complexity
- Worst-case exponential. DLX reduces constant factors via O(1) structural ops.
- Sudoku: 9x9 maps to 324 columns and 729 candidate rows. Typical hard puzzles solve in milliseconds to seconds with MRV.
- Nonogram: Complexity depends on run enumerations per line; prunes via line placement generation and exact cover composition.

Design trade-offs
- DLX vs dense matrix: DLX chosen for speed and low memory with sparse constraints.
- Pluggable heuristics: decouple search from problem-specific strategies.
- Problem mappers isolate I/O and reconstruction from the core.

Alternatives considered
- SAT encoding (CNF + solver): powerful but adds dependency; we prioritize a pure-Python exact cover engine.
- DFS on problem space directly: re-implements pruning that DLX already generalizes.

Testing strategy
- Unit tests for DLX operations and exact cover correctness.
- Sudoku correctness on known instances; multi/no-solution checks.
- Nonogram correctness on 10x10 examples.
- Hypothesis: structural properties (matrix sizes, bijections, cover/uncover invariants).

Benchmarks
- 50 Sudoku samples; report average/max time and solution counts.

