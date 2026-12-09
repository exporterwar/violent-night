# VIOLENT NIGHT — Stake Engine SDK integration scaffold

This directory is designed to be copied into the pinned Math SDK checkout as
`games/violent_night/`. It does not copy sample-game reel strips or sample-game
RTP distributions.

## Current scope
- 7×7 cluster game configuration and SDK-native round lifecycle.
- SDK cluster discovery and event/book generation entry points.
- Base mode (1x) and Bonus Buy (100x) mode declarations.
- 10,000,000 Base and 1,000,000 Bonus Buy diagnostic book-generation defaults.

## Explicitly provisional / not publishable
- `BR0.csv` and `FR0.csv` are deterministic placeholder strips generated from
  current provisional symbol weights. They are not calibrated reel strips.
- The SDK paytable mirrors current provisional `rules.py` tiers for parity; it is
  not a calibrated or approved production paytable.
- Bonus multiplier/Chaser hooks are incomplete and must be wired into the exact
  SDK feature lifecycle after deterministic tests.
- Super Spin 1/2 are omitted because purchase costs and full mechanics are not
  specified. Their 32x/128x start multipliers are not costs.
- No RTP, hit rate, max-win probability, or certification claim is made.

## Integration
The compatibility workflow copies this folder into the pinned SDK checkout
and verifies Python source compilation plus required SDK assets. A full SDK book
generation run is still gated on lifecycle tests, valid reel/paytable calibration,
and SDK/RGS format verification. Execute from the SDK repository root.
