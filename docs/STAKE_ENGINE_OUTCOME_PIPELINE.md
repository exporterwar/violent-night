# VIOLENT NIGHT — Stake Engine outcome pipeline

## Authority and pins

Gameplay authority: OWNER_APPROVED_RULESET.md. Pinned dependencies: Math SDK 141b4e89065ac4400769709a919259a923430c4d; Web SDK 1843d60cedb94b390e641b563f32ad64353bec5e. Do not silently follow upstream main.

## Production architecture

Stake Engine precomputes finite outcomes. The RGS selects a simulation using the published lookup-table weight and returns the matching book events to the frontend. The frontend replays those events; it must not generate outcomes or calculate payouts locally.

## Required publish files

Official Math File Format requires index.json, a headerless LUT CSV per mode and a JSONL or Zstandard-compressed JSONL book per mode. Each LUT row is simulation_id,weight,payout_multiplier; all values are unsigned base-10 integers. The third column and the book's payoutMultiplier must match exactly. Payout multipliers are integer hundredths of base bet (100 = 1.00×). Mode RTP is weighted expected payout divided by the mode cost; do not multiply payouts by cost again. The index.json mode entry contains name, cost, events and weights.

Official source: https://stake-engine.com/docs/math/math-file-format

## Owner-approved modes

| Mode | Cost | Entry / state |
|---|---:|---|
| Base | 1× | Natural Bonus eligibility checked after the full spin cascade; 4+ unique Scatters awards 10 FS |
| Bonus Buy | 50× | Direct 10 FS; starts at 1×; first connection pays 1×, second pays 2×, then doubles to 512× |
| Super Free Spins | 100× | Direct 10 FS; starts at 2×; first connection pays 2×, then doubles to 512× |


Free Spins retrigger on 3 or more unique Scatters across the spin's initial board and cascades; award +5 FS, maximum three retriggers per Bonus round. Natural, Regular Bonus Buy and Super Free Spins multiplier/connection progression all carry forward through retriggers; no reset occurs.

## Implementation status

The canonical SDK candidate is stake-upload/math-sdk/games/violent_night/. Pinned SDK runtime CI #196 passed: pinned Math SDK installation, source compilation, real Base/Bonus Buy/Super Free Spins rounds, 42 adapter/optimization configuration/cross-parity tests and required SDK assets. Math Engine Tests #166 passed 89 tests; Math Simulation Validation #139 passed all three mode diagnostic jobs.

BR0/FR0 are deterministic randomized candidate strips preserving per-reel symbol counts, limiting circular same-symbol runs to three and spacing Scatter stops by at least seven positions. These strips and the paytable remain provisional.

game_optimization.py now declares per-mode target conditions and passes the pinned SDK verify_optimization_input validation. run.py now configures 10,000,000 paid rounds independently for Base, Regular Bonus Buy and Super Free Spins, and contains the complete gated pipeline. SDK_RULES_PARITY_VERIFIED remains False, so no 10M run or book generation has started:
1. Initialize GameConfig and OptimizationSetup.
2. Generate per-mode outcome books with create_books.
3. Generate initial configs.
4. Run OptimizationExecution for Base, Bonus Buy and Super Free Spins.
5. Regenerate configs and execute official RGS format checks.

The pipeline is prepared but not executed. SDK_RULES_PARITY_VERIFIED remains False. No books, LUTs or index.json were generated.

Math Simulation Validation #139 completed after Q15/Q23 updates: Base 10,000 rounds, Bonus Buy 2,500 and Super Free Spins 2,500. Raw observed RTPs were Base 5,081.112%, Regular Bonus Buy 5,410.101% and Super Free Spins 2,982.004%; raw mean/median ratios were 101.62, 1.30 and 1.22. These are unweighted diagnostics, not final RTP or final volatility. The optimizer must prove valid integer LUT weights, exact weighted target RTP, approved mode volatility and distribution quotas before publishing.

## Bonus Chaser — V2 deferred

Bonus Chaser is not part of V1. Its player-controlled continuation/stop does not fit the current single, precomputed, stateless RGS round contract without a separately approved V2 design. Do not include a Chaser purchase, paid mode, payout or UI control in V1. Do not invent an API or settle Chaser client-side.

## Release gates

1. Complete reproducible Python-to-SDK parity for entry-board payout, unique Scatter lifecycle, per-connection multipliers, retriggers and cumulative cap behavior.
2. Run the pinned optimizer in controlled non-publishing validation; verify weighted RTP, integer LUT weights and distribution quotas.
3. Generate per-mode books and LUTs only after parity and optimizer validation; run official format checks and exact payout/hash comparison.
4. Build the complete Web SDK app and replay all generated event sequences; test reconnect and Super Free Spins multiplier display.
5. Confirm provider/Studio bet-mode key and run authorized RGS wallet settlement, interrupted-round recovery and reconnect tests.
6. Keep Bonus Chaser deferred to V2; exclude it from all V1 code, modes, books and frontend.
7. Complete Studio review/upload.

No production-ready, RTP-certified, RGS-tested or Studio-uploaded claim is valid until evidence for each gate is recorded.
