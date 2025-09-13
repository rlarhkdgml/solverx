from solverx.core.exact_cover import exact_cover_solutions


def test_exact_cover_api_counts():
    names = ["A", "B", "C", "D"]
    rows = [
        (0, [0, 1]),
        (1, [2, 3]),
        (2, [0, 2]),
        (3, [1, 3]),
    ]
    sols = list(exact_cover_solutions(names, rows))
    assert len(sols) == 2
    assert [sorted(s) for s in sols] == [[0, 1], [2, 3]]

