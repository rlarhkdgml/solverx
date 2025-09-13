from __future__ import annotations

import math
import random
from collections.abc import Callable, Iterable

from solverx.core.dlx import Column


def select_mrv(columns: Iterable[Column]) -> Column:
    """Minimum remaining values: pick column with smallest size."""
    cols = list(columns)
    if not cols:
        raise ValueError("No active columns")
    return min(cols, key=lambda c: c.size)


def select_leftmost(columns: Iterable[Column]) -> Column:
    cols = list(columns)
    if not cols:
        raise ValueError("No active columns")
    return cols[0]


def _score_entropy(c: Column) -> float:
    # Approximate entropy-based score. Without full distribution context, use log(size+1).
    # This preserves ordering similar to MRV while allowing alternative tie behavior.
    return math.log(max(1, c.size) + 1.0)


def make_selector(
    mode: str = "mrv",
    *,
    rng: random.Random | None = None,
) -> Callable[[Iterable[Column]], Column]:
    """Factory for column selection heuristic.

    - mode: 'mrv'|'size'|'entropy'
    - rng: if provided, break ties randomly in a deterministic way (seeded RNG)
    """

    def selector(columns: Iterable[Column]) -> Column:
        cols: list[Column] = list(columns)
        if not cols:
            raise ValueError("No active columns")
        scores: list[float]
        if mode in ("mrv", "size"):
            scores = [float(c.size) for c in cols]
        elif mode == "entropy":
            scores = [_score_entropy(c) for c in cols]
        else:
            raise ValueError(f"Unknown heuristic mode: {mode}")
        min_score = min(scores)
        idxs = [i for i, s in enumerate(scores) if s == min_score]
        if len(idxs) == 1 or rng is None:
            # Leftmost stable selection if no RNG or unique minimum
            return cols[idxs[0]]
        # Randomized tie-break among equals, using provided RNG
        return cols[rng.choice(idxs)]

    return selector
