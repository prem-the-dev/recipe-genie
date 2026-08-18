#!/usr/bin/env python3
"""recipe-genie — free-stack recipe suggester.

Given the ingredients you already have, suggest recipes from a bundled local
dataset. No network calls, no API keys, no external dependencies: pure Python
standard library.

Persona chain: ARCHITECT -> junior-dev (DEV) -> QA_LEAD -> SECURITY_ENGINEER.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / "data" / "recipes.json"


def load_recipes() -> list[dict]:
    """Load the bundled recipe dataset; return [] if missing (degrade gracefully)."""
    if not DATA.exists():
        return []
    with DATA.open(encoding="utf-8") as fh:
        data = json.load(fh)
    return data if isinstance(data, list) else []


def _norm(token: str) -> str:
    return token.strip().lower()


def suggest(have: list[str], top: int = 5, strict: bool = False) -> list[dict]:
    """Score recipes by how many of *have* ingredients they use.

    Returns a list of dicts: {recipe, coverage, have_count, missing}.
    """
    have_set = {_norm(h) for h in have}
    out = []
    for r in load_recipes():
        ingredients = [_norm(i) for i in r.get("ingredients", [])]
        total = max(1, len(ingredients))
        have_count = sum(1 for i in ingredients if i in have_set)
        coverage = have_count / total
        missing = [i for i in ingredients if i not in have_set]
        if strict and missing:
            continue
        out.append(
            {
                "recipe": r,
                "coverage": coverage,
                "have_count": have_count,
                "missing": missing,
            }
        )
    out.sort(key=lambda x: (x["coverage"], x["have_count"]), reverse=True)
    return out[:top]


def _print_suggestions(results: list[dict]) -> None:
    if not results:
        print("No recipes matched. Try listing more ingredients you have on hand.")
        return
    for res in results:
        r = res["recipe"]
        print(
            f"\n=== {r['name']} "
            f"(coverage {res['coverage'] * 100:.0f}%, "
            f"{res['have_count']} ingredients on hand) ==="
        )
        print("Ingredients: " + ", ".join(r.get("ingredients", [])))
        if res["missing"]:
            print("Missing:    " + ", ".join(res["missing"]))
        print("Steps:")
        for i, step in enumerate(r.get("steps", []), 1):
            print(f"  {i}. {step}")


def cmd_suggest(args: argparse.Namespace) -> int:
    have = [h for h in args.have.split(",") if h.strip()]
    results = suggest(have, top=args.top, strict=args.strict)
    _print_suggestions(results)
    return 0


def cmd_list(args: argparse.Namespace) -> int:
    recipes = load_recipes()
    if not recipes:
        print("No recipes bundled. Check data/recipes.json.")
        return 1
    for r in recipes:
        print(f"- {r['name']}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="recipe-genie",
        description="Suggest recipes from ingredients you have (free-stack, no API).",
    )
    sub = p.add_subparsers(dest="cmd")
    s = sub.add_parser("suggest", help="suggest recipes from ingredients")
    s.add_argument("--have", required=True, help="comma-separated ingredients you have")
    s.add_argument("--top", type=int, default=5, help="max number of recipes")
    s.add_argument("--strict", action="store_true", help="only recipes with zero missing ingredients")
    s.set_defaults(func=cmd_suggest)
    l = sub.add_parser("list", help="list all bundled recipes")
    l.set_defaults(func=cmd_list)
    return p


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not getattr(args, "cmd", None):
        parser.print_help()
        return 1
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
