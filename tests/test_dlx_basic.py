from solverx.core.exact_cover import build_dlx_from_binary_rows


def test_dlx_small_exact_cover_two_solutions():
    # Columns: 0,1,2,3
    col_names = ["A", "B", "C", "D"]
    rows = [
        (0, [0, 1]),
        (1, [2, 3]),
        (2, [0, 2]),
        (3, [1, 3]),
    ]
    dlx = build_dlx_from_binary_rows(col_names, rows)
    sols = list(dlx.search())
    # Two solutions: {0,1} and {2,3}
    assert sorted(sorted(s) for s in sols) == [[0, 1], [2, 3]]


def test_cover_uncover_invariant_sizes():
    col_names = ["A", "B", "C"]
    rows = [
        (0, [0]),
        (1, [1]),
        (2, [2]),
        (3, [0, 1]),
        (4, [1, 2]),
    ]
    dlx = build_dlx_from_binary_rows(col_names, rows)
    # pick first column and cover/uncover, sizes should restore
    c = dlx.choose_column()
    before = [col.size for col in dlx.columns]
    dlx.cover(c)
    dlx.uncover(c)
    after = [col.size for col in dlx.columns]
    assert before == after

