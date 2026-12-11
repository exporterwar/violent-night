# SDK Mapping — VIOLENT NIGHT

Checked: 2026-12-11. Pins: Math SDK 141b4e89065ac4400769709a919259a923430c4d; Web SDK 1843d60cedb94b390e641b563f32ad64353bec5e. Product rules: OWNER_APPROVED_RULESET.md.

| Requirement | Stake Engine contract / project mapping | Status |
|---|---|---|
| Static weighted outcomes | index.json, per-mode LUT CSV and JSONL/JSONL.ZST books; row order matches; payout multiplier must match exactly | Official format reviewed; project outputs not generated |
| Mode costs | BetMode.cost and index.json cost; player debit is base bet × mode cost | Base 1×, Bonus Buy 50× and Super Free Spins 100× configured; generated modes not yet verified |
| 7×7 board | GameConfig.num_reels=7, num_rows=[7]*7 | Configured; pinned SDK runtime smoke test passed |
| Symbols | Exactly 7 paying symbols (SKULL, RAVEN, MASK, J, Q, K, A) + non-paying SCATTER; no WILD or Chaser | Python rules enforce inventory; canonical SDK config and BR0/FR0 strips are stale (legacy W, no SKULL) |
| Cluster rules | SDK cluster calculation hooks | Python diagnostic uses 5+ orthogonal clusters; adapter uses pinned SDK cluster evaluation |
| Wild behavior | No Wild symbol or substitution in V1 | Python evaluator follows no-Wild rules; canonical SDK runtime is blocked by legacy W in BR0/FR0 |
| Cascade | Evaluate, simultaneous remove, gravity/refill, repeat without arbitrary limit | Python implemented; SDK runtime and adapter tests passed; generated-book parity pending |
| Natural Bonus | 4+ unique Scatters across initial board and cascades; 10 FS after cascade completion | Cascade-wide identity tracking and post-cascade trigger implemented; adapter tests passed |
| FS retrigger | 3+ unique Scatters across full FS and cascades; +5, max 3 retriggers | Python and SDK adapter now accept 3+; tests pass; Scatter positions preserved; generated-book/event parity pending |
| Natural/Regular multiplier | First connection pays 1×; second pays 2×; subsequent connections double to 512×; preserves multiplier and connection count through retriggers | Implemented in Python/SDK adapter and frontend handler patch; tests pass |
| Super Free Spins | Cost 100×, 10 FS, starts at 2×; first connection pays 2×; doubles to 512× and carries across retriggers | Mode configured; adapter logic/tests cover 2× first connection and carry-forward |
| Bonus Chaser | V2 deferred; no V1 cost or paid mode | Excluded from V1 math, SDK modes, frontend and publishing; no player-controlled stop in V1 |
| Overall cap | 50,000× base bet | Python settlement and SDK adapter cap logic implemented; final discrete-book cap verification pending |
| Optimization setup | Per-mode conditions and target RTP inputs validated by pinned SDK verify_optimization_input | Implemented; Actions #187 validates Base split 0.001/0.814/0.150/0; the basegame average remains above minimum nonzero payout and Bonus Buy/Super Free Spins 0.965; non-publishing Rust optimizer diagnostic running (workflow #7) |
| Event playback | Pinned Web SDK event types include freeSpinTrigger, freeSpinRetrigger, winInfo, tumbleBoard, updateFreeSpin, freeSpinEnd | Retrigger handler patch preserves the current multiplier for all modes; initial trigger sets mode-specific 1×/2×. Pinned Web SDK build and end-to-end generated-book playback pending |
| RGS lifecycle | Authenticate, play, end-round, replay/reconnect and wallet settlement | No authorized staging test |

## Paytable authority and compatibility blocker\n\n`docs/OWNER_MATH_INPUTS.md` Section 2 is the exact owner-approved 77-entry paytable at the $0.20 reference bet. The Python `DEFAULT_RULES` paytable is still empty, and the SDK `game_config.py` still contains an unapproved legacy/provisional table and SKULL placeholder. Neither implementation is currently aligned to that approved table. Do not treat the SDK placeholder as approved.\n\nThe approved table includes 0.25×, 0.75×, 1.25× and 1.75× entries. The pinned SDK pre-upload verifier requires positive payout integers divisible by 10 (0.10× increments), despite the public file-format description of integer hundredths. Preserve the exact approved table; do not round it or bypass/patch the SDK. Stake Studio/RGS acceptance remains unconfirmed.\n\n## Official publication contract

Stake Engine Math File Format requires index.json with mode name, cost, event-book filename and LUT filename. Each LUT is headerless CSV with unsigned integer simulation_id,weight,payout_multiplier; payout is in hundredths of base bet. Each book line contains id, events and integer payoutMultiplier. The LUT payout and book payout must match exactly. RTP is weighted expected payout divided by mode cost.

Official sources:
- https://stake-engine.com/docs/math/math-file-format
- https://stake-engine.com/docs/math/quick-start
- https://stake-engine.com/docs/math/high-level-structure/game-structure

## Diagnostic and release status

- Python math tests: 89 passed in Actions #166.
- Pinned SDK runtime and 42 adapter/optimization config/cross-parity tests: passed in Actions #196, including 3+ Scatter retriggers, multiplier preservation and 10M-per-mode configuration, plus seeded-board Python/SDK cluster comparisons, natural bonus reel routing, multi-batch force-key persistence and RGS 0.10× payout increments.
- Math Simulation Validation #139 passed Base, Bonus Buy and Super Free Spins diagnostic jobs; raw metrics are recorded in docs/PROJECT_STATUS.md and are not final weighted RTP.
- run.py configures 10M paid rounds for all three modes; execution remains blocked by SDK_RULES_PARITY_VERIFIED=False.
- Seeded raw diagnostics: Base 10,000 rounds; Bonus Buy and Super Free Spins 2,500 each in Actions #133. Raw observed RTPs remain unweighted diagnostics.
- Raw Monte Carlo RTP is not final weighted-book RTP. The 96.5% target has not been proven by integer LUT weights.
- No production books, LUTs or index.json have been committed or uploaded. The separate non-publishing optimizer diagnostic is pending; run.py remains gated by SDK_RULES_PARITY_VERIFIED = False.

## Remaining blockers

1. Complete deterministic Python-to-SDK parity for entry-board payout, connection ordering, multiplier carry/reset, retrigger lifecycle and cumulative cap.
2. Run the pinned weighted-book optimizer in a controlled non-publishing validation; verify integer LUT weights, per-mode 96.5% RTP and quota compliance.
3. Generate books/LUTs only after parity and optimization pass; run official format checks and exact payout/hash comparison.
4. Verify every emitted event and its order against the pinned Web SDK; test playback, reconnect and Super Free Spins multiplier carry-forward.
5. Verify whether player-controlled Chaser stop can be represented by the precomputed outcome/RGS contract. Until proven, exclude it from SDK paid modes.
6. Resolve provider/Studio bet-mode key; complete authorized RGS staging, wallet settlement, recovery and reconnect tests.
7. Complete Studio review/upload.
