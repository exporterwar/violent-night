"""Retired non-publishing pilot; its simulator still models the old WILD-era rules.

Do not use this module to assess V1 reel weights. The simulation engine must
first be migrated to the seven-paying-symbol V1 inventory and approved numeric
calibration inputs must exist.
"""
from __future__ import annotations


def run_pilot(*_args, **_kwargs):
    raise RuntimeError(
        "VIOLENT NIGHT calibration pilot is blocked: the Python simulation "
        "engine still contains WILD-era rules and does not yet model SKULL. "
        "No V1 symbol-weight feasibility result can be produced by this pilot."
    )


def main() -> None:
    run_pilot()


if __name__ == "__main__":
    main()
