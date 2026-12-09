# VIOLENT NIGHT — Stake Engine Math SDK adapter

This directory is an adapter intended to be copied into the pinned Math SDK checkout under `games/violent_night/`. It is not yet a complete or publishable Stake Engine game package.

## Owner-approved modes

- `base`: 1× base bet; natural Scatter bonus is 4+ unique Scatters across the full spin/cascade sequence for 10 Free Spins.
- `bonus_buy`: 50× base bet; direct 10 Free Spins entry.
- `super_free_spins`: 100× base bet; direct 10 Free Spins entry, 2× starting connection multiplier.
- `bonus_chaser`: 4× base bet; player-controlled stop, fresh board, connection progression, and 10,000× feature payout cap. This mode is deliberately not declared in `game_config.py` until a supported RGS/Math SDK representation of player-controlled stopping is verified.

## Required SDK structure and publishing outputs

The pinned SDK template structure includes `run.py`, `game_config.py`, `game_executables.py`, `game_calculations.py`, `game_events.py`, `game_override.py`, `gamestate.py`, `game_optimization.py`, `readme.txt`, `reels/` and generated `library/` directories. The SDK creates `library/publish_files/index.json`, one LUT CSV per mode and the corresponding JSONL/Zstandard book files. Do not hand-author or fabricate generated outcome assets.

## Current limitations

- Paytable and reel strips remain provisional; weights are not RTP calibrated.
- The SDK adapter now tracks unique Scatter objects across the initial board and cascade refills, preserves Scatter symbols through SDK tumbles, and applies the approved per-connection progression in its Free Spin calculation hook. These changes still require successful pinned-runtime CI and event/LUT parity validation.
- Existing event names still require verification against the pinned Web SDK event types and handlers.
- Chaser is not an SDK paid mode because its player-controlled stop semantics are unresolved for precomputed static books.
- Legacy Super Spin 1/2 code is retained separately and must not be confused with the newly approved Super Free Spins mode.

## Validation required

Run the pinned SDK runtime tests, generate sample books, inspect events, run the official RGS format checks and compare every LUT payout against the corresponding book payout. A passing local Python diagnostic suite does not prove SDK parity, RTP certification, RGS staging or Studio acceptance.
