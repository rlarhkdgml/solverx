from solverx.core.exact_cover import build_dlx_from_binary_rows
from solverx.strategies.heuristics import make_selector


def test_seeded_random_tie_break_is_deterministic():
    # Two identical columns in terms of size; selection depends on tie-break RNG
    col_names = ["A", "B"]
    rows = [
        (0, [0]),
        (1, [1]),
    ]
    dlx = build_dlx_from_binary_rows(col_names, rows)

    sel1 = make_selector("mrv", rng=__import__("random").Random(123))
    sel2 = make_selector("mrv", rng=__import__("random").Random(123))

    c1 = dlx.choose_column(sel1)
    c2 = dlx.choose_column(sel2)
    assert c1.name == c2.name
