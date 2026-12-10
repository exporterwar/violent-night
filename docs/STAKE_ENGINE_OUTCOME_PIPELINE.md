# VIOLENT NIGHT — Stake Engine outcome pipeline

## Authority and pins

Gameplay authority: [OWNER_APPROVED_RULESET.md](OWNER_APPROVED_RULESET.md). Pinned dependencies: Math SDK `141b4e89065ac4400769709a919259a923430c4d`; Web SDK `1843d60cedb94b390e641b563f32ad64353bec5e`. Do not silently follow upstream main.

## Production architecture

Stake Engine precomputes finite outcomes. The RGS selects a simulation using the published lookup-table weight and returns the matching book events to the frontend. The frontend replays those events; it must not generate outcomes or calculate payouts locally.

## Required publish files

Official Math File Format requires `index.json`, a headerless LUT CSV per mode and a JSONL or Zstandard-compressed JSONL book per mode. Each LUT row is `simulation_id,weight,payout_multiplier`; all values are unsigned base-10 integers. The third column and the book's `payoutMultiplier` must match exactly. Payout multipliers are integer hundredths of base bet (`100` = 1.00×). Mode RTP is weighted expected payout divided by the mode `cost`; do not multiply payouts by cost again. The `index.json` mode entry contains `name`, `cost`, `events` and `weights`.

Official source: https://stake-engine.com/docs/math/math-file-format

## Owner-approved modes

| Mode | Cost | Entry / state |
|---|---:|---|
| Base | 1× | Natural Bonus eligibility checked after the full spin cascade; 4+ unique Scatters awards 10 FS |
| Bonus Buy | 50× | Direct 10 FS; starts at 1×; first connection pays 1×, second pays 2×, then doubles to 512× |
| Super Free Spins | 100× | Direct 10 FS; starts at 2×; first connection pays 2×, then doubles to 512× |
| Bonus Chaser | 4× | First connection activation-only; second pays 2×; player-controlled stop; not declared in SDK config until a supported static-book/RGS representation is verified |

Free Spins retrigger on exactly 3 or exactly 4 unique Scatters across the spin's initial board and cascades; award +5 FS, maximum three retriggers per Bonus round. Natural and Regular Bonus Buy multiplier resets to 1× on retrigger; Super Free Spins multiplier carries forward.

## Implementation status

The canonical SDK candidate is `stake-upload/math-sdk/games/violent_night/`. Pinned SDK runtime CI run #120 passed: the pinned Math SDK installed, source compiled, the real configuration and game state instantiated, representative Base/Bonus Buy/Super Free Spins rounds executed, adapter unit tests passed, and required entry points/reel assets were present.

The adapter tracks Scatter object identities across the initial board and cascade refills, counts unique Scatters for Natural Bonus and Free Spin retriggers, applies retrigger decisions after the cascade chain, and settles Free Spin connections in ascending raw payout order. Natural/Regular Bonus first connections pay 1×; Super Free Spins first connections pay 2×. These mechanics have adapter test coverage. Full generated-book parity, event playback and production math validation remain pending.

The SDK scaffold remains deliberately non-publishable: reel strips, symbol weights, paytable and distribution quotas are provisional. `run.py` has `SDK_RULES_PARITY_VERIFIED = False` and refuses to generate publish files. Do not bypass this gate or treat a one-round smoke test as final math validation.

## Chaser compatibility blocker

The approved Chaser remains active until a player disables it, including through no-win boards. Its outcome length and payout can therefore depend on player action. The Stake Engine publication model selects a precomputed finite book outcome. Until the pinned SDK/RGS documentation demonstrates a supported player choice/continuation contract, do not claim Chaser is representable as an ordinary fixed precomputed mode. Do not invent an API or settle Chaser client-side.

## Release gates

1. Complete reproducible diagnostic simulations and inspect per-mode RTP, volatility, hit frequency, feature frequency and max-win behavior.
2. Calibrate each paid mode independently; retain 96.5% as a target until measured and validated.
3. Verify generated-book parity for unique Scatter counting, post-cascade trigger timing, exact retriggers and connection-based multipliers.
4. Map every emitted event to pinned Web SDK types and handlers; test complete playback and reconnect.
5. Generate per-mode books and LUTs only after parity/calibration; run official format checks and exact payout/hash comparison.
6. Calculate weighted per-mode RTP and max-win behavior from final book weights.
7. Run authorized RGS staging tests and complete Studio review/upload.

No production-ready, RTP-certified, RGS-tested or Studio-uploaded claim is valid until evidence for each gate is recorded.
