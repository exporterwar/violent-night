# VIOLENT NIGHT — Stake Engine SDK integration scaffold

This directory is designed to be copied into the pinned Math SDK checkout as
`games/violent_night/`. It deliberately does not include copied sample-game
reel strips or sample-game RTP distributions.

## Current scope
- 7×7 cluster game configuration and SDK-native round lifecycle.
- SDK cluster discovery and event/book generation entry points.
- Base mode (1x) and Bonus Buy (100x) mode declarations.
- 10,000,000 Base and 1,000,000 Bonus Buy diagnostic book-generation defaults.

## Explicitly provisional / not publishable
- Reel strips are not yet included. Create and validate VIOLENT NIGHT-specific
  strips from approved symbol weights before running `run.py`.
- The initial paytable values are placeholders solely to prove the SDK adapter
  shape. They are not the existing project's final paytable.
- Bonus multiplier/Chaser hooks are incomplete and must be wired into the exact
  SDK feature lifecycle after deterministic tests.
- Super Spin 1/2 are omitted because purchase costs and full mechanics are not
  specified. Their 32x/128x start multipliers are not costs.
- No RTP, hit rate, max-win probability, or certification claim is made.

## Integration
Copy this folder into the pinned SDK checkout at `games/violent_night/`.
The SDK's normal game runner imports local modules by module name, so execute
from the SDK repository root using the SDK's documented runner conventions.
