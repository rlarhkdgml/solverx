import textwrap

import pytest

from solverx.problems.sudoku import parse_sudoku, solve_sudoku

SUDOKUS = [
    # 10 sample puzzles (easy to medium)
    """
    530070000
    600195000
    098000060
    800060003
    400803001
    700020006
    060000280
    000419005
    000080079
    """,
    """
    005300000
    800000020
    070010500
    400005300
    010070006
    003200080
    060500009
    004000030
    000009700
    """,
    """
    000260701
    680070090
    190004500
    820100040
    004602900
    050003028
    009300074
    040050036
    703018000
    """,
    """
    000000907
    000420180
    000705026
    100904000
    050000040
    000507009
    920108000
    034059000
    507000000
    """,
    """
    300200000
    000107000
    706030500
    070009080
    900020004
    010800050
    009040301
    000702000
    000008006
    """,
    """
    000000000
    000000000
    000000000
    000000000
    000000000
    000000000
    000000000
    000000000
    000000000
    """,
    """
    010500200
    400000005
    000700090
    050080700
    003000100
    006030040
    070004000
    800000006
    002006010
    """,
    """
    800000000
    003600000
    070090200
    050007000
    000045700
    000100030
    001000068
    008500010
    090000400
    """,
    """
    000900802
    000000000
    000000000
    000000000
    000000000
    000000000
    000000000
    000000000
    205006000
    """,
    """
    200080300
    060070084
    030500209
    000105408
    000000000
    402706000
    301007040
    720040060
    004010003
    """,
]
SUDOKUS = SUDOKUS * 2  # total 20 cases


def _grid_from_text(txt: str):
    return parse_sudoku(textwrap.dedent(txt).strip())


@pytest.mark.parametrize("s", SUDOKUS)
def test_sudoku_solve_some_instances(s):
    grid = _grid_from_text(s)
    # Only take the first solution to avoid exhausting the generator
    # on huge-solution cases (e.g., empty grid).
    import itertools

    sols = list(itertools.islice(solve_sudoku(grid), 1))
    assert len(sols) >= 1
    sol = sols[0]
    # solution consistent with givens
    for r in range(9):
        for c in range(9):
            if grid[r][c] != 0:
                assert sol[r][c] == grid[r][c]
