"""Retired WILD-era reel-weight search; not valid for VIOLENT NIGHT V1.

This experiment optimized six paying-symbol counts while fixing WILD=3 and
SCATTER=2. The owner-approved V1 inventory has seven paying symbols, no WILD,
and no approved numeric SKULL weight or reel-count vector. The experiment is
intentionally disabled rather than silently adapting its old assumptions.
"""
from __future__ import annotations


def run_search(*_args, **_kwargs):
    raise RuntimeError(
        "VIOLENT NIGHT reel-distribution search is retired: it assumes six "
        "paying symbols and WILD=3. V1 requires seven paying symbols including "
        "SKULL, no WILD, and explicit owner-approved reel-count inputs."
    )


def main() -> None:
    run_search()


if __name__ == "__main__":
    main()
