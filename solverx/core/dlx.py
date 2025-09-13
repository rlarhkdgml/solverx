# ruff: noqa: S101
from __future__ import annotations

import time
from collections.abc import Callable, Generator, Iterable
from dataclasses import dataclass


@dataclass
class Column:
    name: str
    size: int = 0
    left: Column | None = None
    right: Column | None = None
    up: Node | Column | None = None
    down: Node | Column | None = None

    def __post_init__(self) -> None:
        # self-links until wired
        if self.left is None:
            self.left = self
        if self.right is None:
            self.right = self
        if self.up is None:
            self.up = self
        if self.down is None:
            self.down = self


@dataclass
class Node:
    column: Column
    up: Node | Column
    down: Node | Column
    left: Node | None
    right: Node | None
    row_id: int


Selector = Callable[[Iterable["Column"]], "Column"]


class DLX:
    """Dancing Links exact cover solver.

    Build by providing an iterable of row indices grouped per column occurrence.
    Use `append_row` to add a row that covers a subset of columns.
    """

    def __init__(self, column_names: list[str]) -> None:
        self.header = Column(name="HEADER")
        self.columns: list[Column] = []
        prev: Column = self.header
        for name in column_names:
            c = Column(name=name)
            # link horizontally
            c.left = prev
            c.right = prev.right or self.header
            prev.right = c
            self.header.left = c
            # link vertically to itself
            c.up = c.down = c
            self.columns.append(c)
            prev = c
        self.solution: list[Node] = []

    def append_row(self, row_id: int, columns: Iterable[int]) -> None:
        first: Node | None = None
        prev: Node | None = None
        for col_idx in columns:
            col = self.columns[col_idx]
            # create node
            node = Node(
                column=col,
                up=col.up or col,
                down=col,
                left=None,
                right=None,
                row_id=row_id,
            )
            # vertical link
            assert node.up is not None
            node.up.down = node
            col.up = node
            col.size += 1
            # horizontal link
            if first is None:
                first = node
            if prev is not None:
                node.left = prev
                node.right = first
                prev.right = node
                first.left = node
            else:
                node.left = node
                node.right = node
            prev = node

    # DLX cover/uncover operations
    def cover(self, c: Column) -> None:
        # remove column header
        assert c.left is not None and c.right is not None
        c.right.left = c.left
        c.left.right = c.right
        # remove rows containing a 1 in column c
        i = c.down
        while isinstance(i, Node) and i is not c:  # type: ignore[comparison-overlap]
            j = i.right
            while j is not i:
                # unlink vertically
                assert isinstance(j, Node)
                up: Node | Column = j.up
                down: Node | Column = j.down
                up.down = down
                down.up = up
                j.column.size -= 1
                j = j.right
            i = i.down

    def uncover(self, c: Column) -> None:
        # restore rows in reverse order
        i = c.up
        while isinstance(i, Node) and i is not c:  # type: ignore[comparison-overlap]
            j = i.left
            while j is not i:
                assert isinstance(j, Node)
                up: Node | Column = j.up
                down: Node | Column = j.down
                up.down = j
                down.up = j
                j.column.size += 1
                j = j.left
            i = i.up
        # restore column header
        assert c.left is not None and c.right is not None
        c.right.left = c
        c.left.right = c

    def choose_column(self, heuristic: Selector | None = None) -> Column:
        # iterate active columns from header.right cycle
        cols: list[Column] = []
        c = self.header.right
        while isinstance(c, Column) and c is not self.header:
            cols.append(c)
            c = c.right
        if not cols:
            return self.header
        if heuristic is None:
            # default: MRV (minimum size)
            return min(cols, key=lambda x: x.size)
        return heuristic(cols)

    def search(
        self,
        heuristic: Callable[[Iterable[Column]], Column] | None = None,
        *,
        limit_nodes: int | None = None,
        timeout: float | None = None,
        _counter: list[int] | None = None,
        _t0: float | None = None,
    ) -> Generator[list[int], None, None]:
        # yield lists of row_ids forming an exact cover
        if _counter is None:
            _counter = [0]
        if _t0 is None:
            _t0 = time.perf_counter()
        if timeout is not None and (time.perf_counter() - _t0) >= timeout:
            return
        if limit_nodes is not None and _counter[0] >= limit_nodes:
            return
        if self.header.right is self.header:
            # solved
            yield [n.row_id for n in self.solution]
            return
        c = self.choose_column(heuristic)
        if c is self.header:
            yield [n.row_id for n in self.solution]
            return
        self.cover(c)
        r = c.down
        while isinstance(r, Node) and r is not c:  # type: ignore[comparison-overlap]
            # budget/time checks
            if timeout is not None and (time.perf_counter() - _t0) >= timeout:
                break
            if limit_nodes is not None and _counter[0] >= limit_nodes:
                break
            self.solution.append(r)
            _counter[0] += 1
            j = r.right
            while j is not r:
                assert isinstance(j, Node)
                self.cover(j.column)
                j = j.right
            yield from self.search(
                heuristic,
                limit_nodes=limit_nodes,
                timeout=timeout,
                _counter=_counter,
                _t0=_t0,
            )
            # backtrack
            self.solution.pop()
            j = r.left
            while j is not r:
                assert isinstance(j, Node)
                self.uncover(j.column)
                j = j.left
            r = r.down
        self.uncover(c)
