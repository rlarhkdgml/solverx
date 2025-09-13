from solverx.problems.nonogram import line_placements, solve_nonogram


def test_line_placements_basic():
    assert line_placements(5, []) == [[0, 0, 0, 0, 0]]
    # length 5, runs [2]
    outs = line_placements(5, [2])
    assert all(len(o) == 5 for o in outs)
    assert any(o == [1, 1, 0, 0, 0] for o in outs)
    assert any(o == [0, 0, 0, 1, 1] for o in outs)


def test_nonogram_10x10_examples_two():
    # Two intentionally UNSAT 10x10 patterns (should yield zero solutions)
    rows = [
        [3],
        [1, 1],
        [3],
        [1, 1],
        [3],
        [1, 1],
        [3],
        [1, 1],
        [3],
        [1, 1],
    ]
    cols = [
        [5],
        [],
        [5],
        [],
        [5],
        [],
        [5],
        [],
        [5],
        [],
    ]
    sols = list(solve_nonogram(rows, cols))
    assert len(sols) == 0

    rows2 = [[2], [2], [2], [2], [2], [2], [2], [2], [2], [2]]
    cols2 = [[10]]
    cols2.extend([[] for _ in range(9)])
    sols2 = list(solve_nonogram(rows2, cols2))
    assert len(sols2) == 0
