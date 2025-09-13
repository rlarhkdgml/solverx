from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Generator, Iterable, List, Optional


@dataclass
class Column:
    name: str
    size: int = 0
    left: "Column" | None = None
    right: "Column" | None = None
    up: "Node" | None = None
    down: "Node" | None = None

    def __post_init__(self) -> None:
        # self-links until wired
        if self.left is None:
            self.left = self
        if self.right is None:
            self.right = self
        if self.up is None:
            self.up = self  # type: ignore[assignment]
        if self.down is None:
            self.down = self  # type: ignore[assignment]


@dataclass
class Node:
    column: Column
    up: "Node" | Column
    down: "Node" | Column
    left: "Node"
    right: "Node"
    row_id: int


class DLX:
    """Dancing Links exact cover solver.

    Build by providing an iterable of row indices grouped per column occurrence.
    Use `append_row` to add a row that covers a subset of columns.
    """

    def __init__(self, column_names: List[str]) -> None:
        self.header = Column(name="HEADER")
        self.columns: List[Column] = []
        prev: Column = self.header
        for name in column_names:
            c = Column(name=name)
            # link horizontally
            c.left = prev
            c.right = prev.right or self.header
            prev.right = c
            self.header.left = c
            # link vertically to itself
            c.up = c.down = c  # type: ignore[assignment]
            self.columns.append(c)
            prev = c
        self.solution: List[Node] = []

    def append_row(self, row_id: int, columns: Iterable[int]) -> None:
        first: Optional[Node] = None
        prev: Optional[Node] = None
        for col_idx in columns:
            col = self.columns[col_idx]
            # create node
            node = Node(
                column=col,
                up=col.up or col,
                down=col,  # type: ignore[assignment]
                left=None,  # type: ignore[arg-type]
                right=None,  # type: ignore[arg-type]
                row_id=row_id,
            )
            # vertical link
            assert node.up is not None
            node.up.down = node  # type: ignore[assignment]
            col.up = node  # type: ignore[assignment]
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
                up = j.up
                down = j.down
                assert up is not None and down is not None
                up.down = down  # type: ignore[assignment]
                down.up = up  # type: ignore[assignment]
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
                up = j.up
                down = j.down
                assert up is not None and down is not None
                up.down = j  # type: ignore[assignment]
                down.up = j  # type: ignore[assignment]
                j.column.size += 1
                j = j.left
            i = i.up
        # restore column header
        assert c.left is not None and c.right is not None
        c.right.left = c
        c.left.right = c

    def choose_column(self, heuristic: Optional[Callable[[Iterable[Column]], Column]] = None) -> Column:
        # iterate active columns from header.right cycle
        cols: List[Column] = []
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
        heuristic: Optional[Callable[[Iterable[Column]], Column]] = None,
    ) -> Generator[List[int], None, None]:
        # yield lists of row_ids forming an exact cover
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
            self.solution.append(r)
            j = r.right
            while j is not r:
                assert isinstance(j, Node)
                self.cover(j.column)
                j = j.right
            yield from self.search(heuristic)
            # backtrack
            self.solution.pop()
            j = r.left
            while j is not r:
                assert isinstance(j, Node)
                self.uncover(j.column)
                j = j.left
            r = r.down
        self.uncover(c)

