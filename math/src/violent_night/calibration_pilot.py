"""Retired non-publishing pilot; not valid for the amended V1 calibration.

Do not use this module to assess V1 reel weights. Approved SKULL payout tiers,
BR0/FR0 stop counts and Python/SDK parity must exist before a replacement pilot
can produce meaningful V1 evidence.
"""
from __future__ import annotations


def run_pilot(*_args, **_kwargs):
    raise RuntimeError(
        "VIOLENT NIGHT calibration pilot is blocked: approved SKULL tiers and "
        "BR0/FR0 reel-stop counts do not exist, and Python/SDK parity is not "
        "verified. No V1 symbol-weight feasibility result can be produced."
    )


def main() -> None:
    run_pilot()


if __name__ == "__main__":
    main()
