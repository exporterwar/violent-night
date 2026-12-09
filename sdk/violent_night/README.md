# VIOLENT NIGHT — Stake Engine SDK integration scaffold

This directory is a development adapter intended to be copied into the pinned Math SDK checkout as `games/violent_night/`.

## What exists

- A 7×7 SDK configuration and game-state adapter.
- Cluster calculation hooks using the SDK's cluster evaluator.
- A Base mode and Bonus Buy mode declaration.
- Placeholder BR0/FR0 reel strips and a runner scaffold.
- Feature hooks and a small deterministic unit-test file.

## Not approved and not publishable

The following SDK configuration values are provisional development assumptions, not owner-approved product rules:

- Paytable and placeholder reel strips.
- Scatter trigger thresholds and awarded-spin mapping.
- Forced distribution quotas and their conditions.
- Legacy in-bonus Chaser-symbol collection threshold/award (not the paid Bonus Chaser mode) and Scatter retrigger multi-group behavior.
- Bonus multiplier growth behavior.

These assumptions must not be used to claim a calibrated RTP, feature frequency, volatility profile or production-ready outcome distribution. Do not extend them into new modes without resolving the P0 decision register.

## Paid modes

The SDK configuration currently declares only:
- Base: 1×
- Bonus Buy: 100×

Bonus Chaser (4× cost, 10 Free Spins), Super Spin 1 (250× cost, 32× starting multiplier) and Super Spin 2 (1,000× cost, 128× starting multiplier) are not yet declared in this SDK config. Their Python diagnostic simulation is not equivalent to SDK-native book generation.

## Running and validation

The SDK compatibility workflow installs the pinned Math SDK, instantiates the configuration/state, performs lifecycle smoke tests and runs the local test file. Passing that workflow proves only the exact checks it executes; it does not certify RTP, complete game mechanics, LUT/book consistency, Web SDK playback, RGS staging or Studio publishing.

See `docs/STAKE_ENGINE_OUTCOME_PIPELINE.md`, `docs/OPEN_DECISIONS.md` and `docs/RELEASE_CHECKLIST.md` before changing this scaffold.
