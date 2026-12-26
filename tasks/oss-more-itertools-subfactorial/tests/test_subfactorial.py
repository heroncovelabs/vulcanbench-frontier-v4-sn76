from math import e, factorial
from unittest import TestCase

import more_itertools as mi


class SubfactorialTests(TestCase):
    def test_known_values(self):
        actual = [mi.subfactorial(n) for n in range(8)]
        expected = [1, 0, 1, 2, 9, 44, 265, 1854]
        self.assertEqual(actual, expected)

    def test_matches_derangements_length(self):
        for n in range(8):
            with self.subTest(n=n):
                expected = mi.ilen(mi.derangements(range(n)))
                self.assertEqual(mi.subfactorial(n), expected)

    def test_matches_derangements_of_strings(self):
        self.assertEqual(mi.subfactorial(4), 9)
        self.assertEqual(mi.ilen(mi.derangements('abcd')), 9)
        self.assertEqual(mi.subfactorial(7), 1854)
        self.assertEqual(mi.ilen(mi.derangements('epsilon')), 1854)

    def test_matches_rounded_closed_form(self):
        for n in range(1, 12):
            with self.subTest(n=n):
                self.assertEqual(
                    mi.subfactorial(n), round(factorial(n) / e)
                )

    def test_large_value_is_exact(self):
        # Too large to be represented exactly by a float
        self.assertEqual(mi.subfactorial(20), 895014631192902121)

    def test_returns_int(self):
        for n in (0, 1, 2, 25):
            with self.subTest(n=n):
                self.assertIs(type(mi.subfactorial(n)), int)

    def test_negative(self):
        for n in (-1, -2, -100):
            with self.subTest(n=n):
                with self.assertRaises(ValueError):
                    mi.subfactorial(n)

    def test_exported(self):
        self.assertIn('subfactorial', mi.more.__all__)
