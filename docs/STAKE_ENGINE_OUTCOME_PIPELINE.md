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
| Bonus Buy | 50× | Direct 10 FS; 1× blank start; first connection activates, second pays 2×, then doubles to 512× |
| Super Free Spins | 100× | Direct 10 FS; starts at 2×; first connection pays 2×, then doubles to 512× |
| Bonus Chaser | 4× | Player-controlled stop; not declared in SDK config until a supported static-book/RGS representation is verified |

Free Spins retrigger on exactly 3 or exactly 4 unique Scatters across the spin's initial board and cascades; award +5 FS, maximum three retriggers per Bonus round. Natural and Regular Bonus Buy multiplier resets on retrigger; Super Free Spins multiplier carries forward.

## Implementation status

The SDK adapter now overrides the stock Base Game anti-Scatter reroll so natural 4+ Scatter triggers can occur on ordinary Base reels. It tracks Scatter object identities across the initial board and all cascade refills, retains strong references to prevent Python object-id reuse, and applies exact 3/4 retriggers after the cascade loop. Scatters remain non-paying and therefore survive the pinned SDK tumble filter. The adapter also settles Free Spin connections in ascending raw payout order. These changes are under pinned-runtime CI validation; passing tests and event/LUT parity are not yet established.

The SDK adapter remains incomplete: its standard freegame trigger hook has not yet been proven to count unique Scatters across cascades; its current cluster calculation path has not yet been proven to implement the per-winning-connection multiplier progression; the event contract is not yet mapped to the pinned Web SDK. Do not treat the SDK scaffold's provisional distributions, reel strips or event hooks as final math.

## Chaser compatibility blocker

The approved Chaser remains active until a player disables it, including through no-win boards. The outcome length and payout can therefore depend on player action. The Stake Engine publication model described above selects a precomputed finite book outcome. Until the pinned SDK/RGS documentation demonstrates a supported player choice/continuation contract, do not claim Chaser is representable as an ordinary fixed precomputed mode. Do not invent an API or settle Chaser client-side.

## Release gates

1. Verify pinned SDK source interfaces and build the complete template-shaped `games/violent_night/` project.
2. Implement SDK parity for unique Scatter counting, post-cascade trigger timing, exact retriggers and connection-based multipliers.
3. Map every emitted event to pinned Web SDK types and handlers; test complete playback and reconnect.
4. Generate per-mode books and LUTs; run official format checks and exact payout/hash comparison.
5. Calculate weighted per-mode RTP and exact max-win probability from final book weights.
6. Run authorized RGS staging tests and complete Studio review/upload.

No production-ready, RTP-certified, RGS-tested or Studio-uploaded claim is valid until evidence for each gate is recorded.
