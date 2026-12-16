# Dominance Mobius

Compute cumulative sums and their inverse for a stream of integer labels.
Entry j contributes to entry i exactly when j ≤ i and label[j] ≤ label[i].
This is useful when a measurement includes all earlier measurements below its
threshold, and you need the individual measurements back.

Python 3.10+, standard library only. Copy `dominance_mobius.py` alongside your
script.

```python
>>> from dominance_mobius import Dominance
>>> d = Dominance([7, 2, 7, 4])
>>> totals = d.cumulative([6, 5, -2, 1])
>>> totals
(6, 5, 9, 6)
>>> d.inverse(totals)
(6, 5, -2, 1)
>>> d.row(1)
(0, 1, -1, -1)

```

`row(i)` returns all interval Möbius coefficients starting at zero-based
index i. Incomparable entries contribute zero. Equal labels are ordered by
index; equal-label entries are not collapsed into a single observation.
Arguments are iterables of built-in integers; booleans are rejected. Results
are tuples of exact, arbitrary-precision integers.

For n entries with m distinct labels, coordinate compression is performed
once. Each transform uses O(n log(m+1)) arithmetic operations and O(n+m)
space, including the materialized input and output. A Fenwick tree stores
forward contributions; inverse mode subtracts each prefix before inserting
the recovered value. Very large integer operations have nonconstant bit cost.

Run tests with `python -m unittest -q` and `python -m doctest README.md`.
The suite compares 6,015 rows against explicit chain enumeration and checks
400 seeded random signed datasets against a direct summation oracle.

MIT licensed.
