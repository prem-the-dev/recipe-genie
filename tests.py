#!/usr/bin/env python3
"""Tests for recipe-genie (stdlib unittest — no external deps)."""
import unittest

from recipe_genie import suggest, load_recipes


class TestRecipeGenie(unittest.TestCase):
    def test_load_recipes_nonempty(self):
        self.assertTrue(len(load_recipes()) > 0)

    def test_suggest_returns_sorted(self):
        res = suggest(["eggs", "milk", "butter"], top=3)
        self.assertTrue(res)
        # highest coverage first
        covs = [r["coverage"] for r in res]
        self.assertEqual(covs, sorted(covs, reverse=True))

    def test_suggest_uses_have(self):
        res = suggest(["eggs", "milk", "butter"], top=1)
        top = res[0]["recipe"]["name"]
        # eggs+milk+butter matches Scrambled Eggs / Omelette strongly
        self.assertIn(top, ("Scrambled Eggs", "Omelette"))

    def test_strict_filters_missing(self):
        # an empty pantry with strict=True yields nothing
        res = suggest([], top=5, strict=True)
        # recipes always have ingredients, so strict with empty pantry => empty
        self.assertEqual(res, [])

    def test_top_limit(self):
        res = suggest(["salt"], top=2)
        self.assertLessEqual(len(res), 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
