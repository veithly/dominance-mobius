"""Exact cumulative and inverse transforms for a sequence ordered by index and value."""

from collections.abc import Iterable


def _integers(values: Iterable[int]) -> tuple[int, ...]:
    data = tuple(values)
    if any(type(value) is not int for value in data):
        raise TypeError("expected built-in integers")
    return data


class Dominance:
    """Compress integer labels once; repeated transforms each have independent state."""

    __slots__ = ("_indices", "_distinct")

    def __init__(self, labels: Iterable[int]) -> None:
        values = _integers(labels)
        index = {value: i for i, value in enumerate(sorted(set(values)), 1)}
        self._indices = tuple(index[value] for value in values)
        self._distinct = len(index)

    def __len__(self) -> int:
        return len(self._indices)

    def _run(self, data: Iterable[int], inverse: bool) -> tuple[int, ...]:
        values = _integers(data)
        if len(values) != len(self):
            raise ValueError("expected one value per label")
        tree = [0] * (self._distinct + 1)
        out = []
        for idx, value in zip(self._indices, values):
            total = 0
            position = idx
            while position:
                total += tree[position]
                position &= position - 1
            # Earlier equal labels are included; do not insert the current value
            # before the query, since its coefficient on the diagonal is one.
            local = value - total if inverse else value
            out.append(local if inverse else local + total)
            while idx < len(tree):
                tree[idx] += local
                idx += idx & -idx
        return tuple(out)

    def cumulative(self, values: Iterable[int]) -> tuple[int, ...]:
        """Sum entries whose indices and labels are both at most the current ones."""
        return self._run(values, False)

    def inverse(self, totals: Iterable[int]) -> tuple[int, ...]:
        """Recover the original integer values from cumulative totals."""
        return self._run(totals, True)

    def row(self, start: int) -> tuple[int, ...]:
        """Return all interval Möbius coefficients with bottom index start."""
        if type(start) is not int:
            raise TypeError("start must be a built-in integer")
        if not 0 <= start < len(self):
            raise IndexError("start outside sequence")
        return self.inverse(int(i == start) for i in range(len(self)))
