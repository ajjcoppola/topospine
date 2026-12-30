"""Independent exhaustive regression gate: no TopoSpine operations in the oracle."""
from functools import lru_cache
from itertools import product

import pytest

from topospine.cover.espresso_variants import espresso_horn_minimize


@pytest.mark.parametrize("lp", [False, True])
@pytest.mark.parametrize("n", [1, 2, 3])
def test_all_small_truth_tables(n, lp):
    points = [format(i, f"0{n}b") for i in range(2**n)]
    masks = {
        c: sum(1 << i for i, p in enumerate(points)
               if all(x == "-" or x == y for x, y in zip(c, p)))
        for c in map("".join, product("01-", repeat=n))
    }

    @lru_cache(None)
    def optimum(required, legal):
        if not required:
            return 0
        first = required & -required
        return 1 + min(optimum(required & ~m, legal) for m in masks.values()
                       if m & first and not m & ~legal)

    for labels in product("01-", repeat=len(points)):
        on = [p for p, l in zip(points, labels) if l == "1"]
        dc = [p for p, l in zip(points, labels) if l == "-"]
        required = sum(masks[p] for p in on)
        legal = required | sum(masks[p] for p in dc)
        result = espresso_horn_minimize(on, dc_cubes=dc, use_lp_bound=lp)
        union = 0
        for cube in result.cover_strs:
            union |= masks[cube]
        assert not (required & ~union or union & ~legal), (on, dc, result)
        best = optimum(required, legal)
        assert result.lower_bound <= best == result.cost == result.upper_bound == len(result.cover)
        assert not result.certified_optimal or result.lower_bound == best
