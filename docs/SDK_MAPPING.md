# SDK Mapping — VIOLENT NIGHT

Checked: 2026-12-10. Pins: Math SDK `141b4e89065ac4400769709a919259a923430c4d`; Web SDK `1843d60cedb94b390e641b563f32ad64353bec5e`. Product rules: `OWNER_APPROVED_RULESET.md`.

| Requirement | Stake Engine contract / project mapping | Status |
|---|---|---|
| Static weighted outcomes | `index.json`, per-mode LUT CSV and JSONL/JSONL.ZST books; row order matches; payout multiplier must match exactly | Official format reviewed; project outputs not generated |
| Mode costs | `BetMode.cost` and `index.json` `cost`; player debit is base bet × mode cost | Base 1×, Bonus Buy 50× and Super Free Spins 100× configured; verify generated modes |
| 7×7 board | `GameConfig.num_reels=7`, `num_rows=[7]*7` | Configured; pinned SDK runtime smoke test passed |
| Symbols | 6 pay + WILD + SCATTER; no Chaser symbol | Config and BR0/FR0 strips use approved internal codes; strip weights remain provisional |
| Cluster rules | SDK cluster calculation hooks | Python diagnostic uses 5+ orthogonal clusters; adapter uses pinned SDK cluster evaluation |
| Single-use Wild | Each Wild belongs to at most one winning cluster per board evaluation | Python and SDK adapter logic implemented; adapter tests passed |
| Cascade | Evaluate, simultaneous remove, gravity/refill, repeat without arbitrary limit | Python implemented; SDK runtime and adapter tests passed; generated-book parity pending |
| Natural Bonus | 4+ unique Scatters across initial board and cascades; 10 FS after cascade completion | Cascade-wide identity tracking and post-cascade trigger implemented; adapter tests passed |
| FS retrigger | Exactly 3 or 4 unique Scatters across full FS and cascades; +5, max 3 retriggers | Adapter logic and exact-count/reset tests implemented; generated-book/event parity pending |
| Natural/Regular multiplier | First connection pays 1×; second pays 2×; subsequent connections double to 512×; resets to 1× on retrigger | Implemented in Python/SDK adapter; SDK tests explicitly cover first connection at 1× |
| Super Free Spins | Cost 100×, 10 FS, starts at 2×; first connection pays 2×; doubles to 512× and carries across retriggers | Mode configured; adapter logic/tests cover 2× first connection and carry-forward |
| Bonus Chaser | Cost 4×; first connection activation-only; second pays 2×; player-controlled stop; 10,000× payout cap | Python diagnostic state model exists; excluded from SDK paid modes pending static-book/RGS stop contract |
| Overall cap | 50,000× base bet | Python settlement and SDK adapter cap logic implemented; final discrete-book cap verification pending |
| Event playback | Pinned Web SDK event types include `freeSpinTrigger`, `freeSpinRetrigger`, `winInfo`, `tumbleBoard`, `updateFreeSpin`, `freeSpinEnd` | Event names/source reviewed; standard `updateGlobalMult` used for connection progression; end-to-end generated-book playback pending |
| RGS lifecycle | Authenticate, play, end-round, replay/reconnect and wallet settlement | No authorized staging test |

## Official publication contract

Stake Engine Math File Format requires `index.json` with mode name, cost, event-book filename and LUT filename. Each LUT is headerless CSV with unsigned integer `simulation_id,weight,payout_multiplier`; payout is in hundredths of base bet. Each book line contains `id`, `events` and integer `payoutMultiplier`. The LUT payout and book payout must match exactly. RTP is weighted expected payout divided by mode cost.

Official sources:
- https://stake-engine.com/docs/math/math-file-format
- https://stake-engine.com/docs/math/quick-start
- https://stake-engine.com/docs/math/high-level-structure/game-structure

## Remaining blockers

1. Calibrate BR0/FR0 reel distributions, symbol weights and paytable; current values are provisional.
2. Complete reproducible per-mode diagnostic simulations and inspect their reports.
3. Verify complete generated-book Scatter lifecycle, payout and retrigger parity.
4. Verify every emitted event and its order against the pinned Web SDK; test playback, reconnect and Super Free Spins multiplier carry-forward.
5. Verify whether player-controlled Chaser stop can be represented by the precomputed outcome/RGS contract. Until proven, exclude it from SDK paid modes.
6. Generate books/LUTs only after parity and calibration; run official format checks and exact payout/hash comparison.
7. Calculate weighted per-mode RTP and max-win behavior from final book weights; run authorized RGS staging.

The pinned SDK runtime smoke test and adapter unit tests passed in Actions #120. These checks do not prove complete SDK parity, RTP certification, RGS compatibility or Studio readiness.
