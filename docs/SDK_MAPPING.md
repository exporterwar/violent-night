# SDK Mapping — VIOLENT NIGHT

Checked: 2026-12-10. Pins: Math SDK `141b4e89065ac4400769709a919259a923430c4d`; Web SDK `1843d60cedb94b390e641b563f32ad64353bec5e`. Product rules: `OWNER_APPROVED_RULESET.md`.

| Requirement | Stake Engine contract / project mapping | Status |
|---|---|---|
| Static weighted outcomes | `index.json`, per-mode LUT CSV and JSONL/JSONL.ZST books; row order matches; payout multiplier must match exactly | Official format verified; project outputs not generated |
| Mode costs | `BetMode.cost` and `index.json` `cost`; player debit is base bet × mode cost | Base 1×, Bonus Buy 50× and Super Free Spins 100× configured in scaffold; verify generated modes |
| 7×7 board | `GameConfig.num_reels=7`, `num_rows=[7]*7` | Scaffold configured; SDK runtime pending |
| Symbols | 6 pay + WILD + SCATTER; no Chaser symbol | Config and current BR0/FR0 strips use approved internal codes; strip weights remain provisional |
| Cluster rules | SDK cluster calculation hooks | Python diagnostic uses 5+ orthogonal clusters; exact SDK parity pending |
| Single-use Wild | Each Wild belongs to at most one winning cluster per board evaluation | Python updated; SDK cluster allocator parity pending |
| Cascade | Evaluate, simultaneous remove, gravity/refill, repeat without arbitrary limit | Python updated; SDK lifecycle parity pending |
| Natural Bonus | 4+ unique Scatters across initial board and cascades; 10 FS after cascade completion | Python updated; SDK standard hook still final-board oriented; parity pending |
| FS retrigger | Exactly 3 or 4 unique Scatters across full FS and cascades; +5, max 3 retriggers | Python updated; SDK interim hook checks final board only; not production parity |
| Natural/regular multiplier | First connection activation-only, second 2×, then doubles to 512×; resets on retrigger | Python diagnostic updated; SDK per-cluster payout path not implemented |
| Super Free Spins | Cost 100×, 10 FS, starts at 2×, first connection pays 2×, doubles to 512×, carries across retriggers | Python diagnostic and SDK mode scaffold updated; SDK payout progression not verified |
| Bonus Chaser | Cost 4×; player-controlled stop; 10,000× payout cap | Python state model exists; not declared as SDK mode due static-book/player-choice blocker |
| Overall cap | 50,000× base bet | Python settlement cap; SDK per-mode cap configured; exact discrete outcome check pending |
| Event playback | Pinned Web SDK supports `freeSpinTrigger`, `freeSpinRetrigger`, `winInfo`, `tumbleBoard`, `updateFreeSpin`, `freeSpinEnd` | Standard event names/types confirmed in source; per-cluster `winInfo.meta.globalMult` is the supported display path; end-to-end book playback not yet tested |
| RGS lifecycle | Authenticate, play, end-round, replay/reconnect and wallet settlement | No authorized staging test |

## Official publication contract

Stake Engine Math File Format requires `index.json` with mode name, cost, event-book filename and LUT filename. Each LUT is headerless CSV with unsigned integer `simulation_id,weight,payout_multiplier`; payout is in hundredths of base bet. Each book line contains `id`, `events` and integer `payoutMultiplier`. The LUT payout and book payout must match exactly. RTP is weighted expected payout divided by mode cost.

Official sources:
- https://stake-engine.com/docs/math/math-file-format
- https://stake-engine.com/docs/math/quick-start
- https://stake-engine.com/docs/math/high-level-structure/game-structure

## Blockers

1. Calibrate and approve BR0/FR0 reel distributions; current strips contain no legacy `C` code but their weights remain provisional.
2. Implement SDK cascade-wide unique Scatter tracking and post-cascade feature trigger timing.
3. Implement per-winning-cluster connection multipliers in the SDK calculation/event path.
4. Verify whether a player-controlled Chaser stop can be represented by the precomputed outcome/RGS contract. Until proven, exclude it from the SDK paid modes.
5. Validate the complete Math SDK event stream against pinned Web SDK playback, including winInfo overlay/multiplier metadata and retrigger Scatter positions; no custom event is currently required by the adapter.
6. Generate books/LUTs, run official format checks, calibrate each mode independently and test RGS staging.

A source audit or config smoke test does not prove full SDK parity, RTP certification, or Studio readiness.
