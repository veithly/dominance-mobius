from itertools import product
from random import Random
from unittest import TestCase

from dominance_mobius import Dominance


def reference(labels, data):
    return tuple(sum(data[j] for j in range(i + 1) if labels[j] <= key)
                 for i, key in enumerate(labels))


def chains(labels, start):
    # Alternating counts of every strictly increasing index chain beginning
    # at start. Adjacent labels may tie.
    counts = [0] * len(labels)
    stack = [(start, 1)]
    while stack:
        i, sign = stack.pop()
        counts[i] += sign
        stack.extend((j, -sign) for j in range(i + 1, len(labels))
                     if labels[i] <= labels[j])
    return tuple(counts)


class TransformTests(TestCase):
    def test_all_small_words(self):
        words = rows = 0
        for size in range(7):
            for labels in product((-3, 0, 2), repeat=size):
                words += 1
                obj = Dominance(iter(labels))
                data = tuple(i * i - 3 for i in range(size))
                totals = reference(labels, data)
                self.assertEqual(obj.cumulative(iter(data)), totals)
                self.assertEqual(obj.inverse(iter(totals)), data)
                for start in range(size):
                    self.assertEqual(obj.row(start), chains(labels, start))
                    rows += 1
        self.assertEqual((words, rows), (1093, 6015))

    def test_random_signed_data(self):
        rng = Random(713)
        for _ in range(400):
            labels = [rng.randrange(-10, 11) for _ in range(rng.randrange(80))]
            weights = [rng.randrange(-10**50, 10**50) for _ in labels]
            obj = Dominance(labels)
            self.assertEqual(obj.cumulative(weights), reference(labels, weights))
            self.assertEqual(obj.cumulative(obj.inverse(weights)), tuple(weights))

    def test_monotone_and_ties(self):
        self.assertEqual(Dominance([1] * 4).row(1), (0, 1, -1, 0))
        self.assertEqual(Dominance([8, 3, -1]).inverse([3, -4, 9]), (3, -4, 9))
        self.assertEqual(Dominance(range(4)).inverse([5, 7, 6, 4]), (5, 2, -1, -2))

    def test_wide_integers_and_reuse(self):
        v = 10**120
        obj = Dominance([v, -v, 0, v])
        self.assertEqual(obj.cumulative([1, -v, 2, 3]), (1, -v, 2-v, 6-v))
        self.assertEqual(obj.row(1), (0, 1, -1, 0))
        self.assertEqual(obj.row(0), (1, 0, 0, -1))

    def test_invalid_input(self):
        obj = Dominance([1])
        for x in (True, 1.0, "2", None):
            with self.assertRaises(TypeError):
                Dominance([x])
            with self.assertRaises(TypeError):
                obj.inverse([x])
            with self.assertRaises(TypeError):
                obj.row(x)
        for x in (-1, 1):
            with self.assertRaises(IndexError):
                obj.row(x)
        with self.assertRaises(ValueError):
            obj.cumulative([])
        with self.assertRaises(IndexError):
            Dominance([]).row(0)
