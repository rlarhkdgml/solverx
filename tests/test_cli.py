import json
import textwrap
from pathlib import Path

from solverx.cli.main import main


def test_cli_sudoku_one_solution(tmp_path: Path, capsys):
    p = tmp_path / "sudoku.txt"
    p.write_text(
        textwrap.dedent(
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
            """
        ).strip()
    )
    rc = main([str(p), "-t", "sudoku", "-n", "1"])
    assert rc == 0
    out = capsys.readouterr().out
    assert "solutions:" in out


def test_cli_nonogram_one_solution(tmp_path: Path, capsys):
    p = tmp_path / "nonogram.json"
    data = {"rows": [[1], [1]], "cols": [[1], [1]]}
    p.write_text(json.dumps(data))
    rc = main([str(p), "-t", "nonogram", "-n", "1"])
    assert rc == 0
    out = capsys.readouterr().out
    assert "solutions:" in out

