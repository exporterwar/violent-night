# Stake Engine upload workspace

**Current state: NOT PUBLISHABLE.** The canonical Math SDK candidate is stake-upload/math-sdk/games/violent_night/. Latest verified evidence: Python Math Engine Tests #166 passed 89 tests; Math Simulation Validation #139 passed all three diagnostic jobs; pinned SDK Runtime #196 passed with 42 adapter/config/parity tests. Q15/Q23 are implemented: all bonus retriggers preserve multiplier progression, and 3+ unique Scatters award +5 Free Spins, up to three retriggers.

The gated run.py configuration now assigns 10 million paid rounds to each of Base, Regular Bonus Buy and Super Free Spins. SDK_RULES_PARITY_VERIFIED remains False, so the 10M simulations and book generation have not started.

## RTP

Exact theoretical mode RTP is the weighted mean payout from the final integer LUT divided by mode cost:

    RTP(mode) = (sum(weight_i * payout_i_in_base_bet_units) / sum(weight_i)) / mode_cost

The RGS debit is base bet × mode cost. At 96.5% target, expected weighted payout is 0.965× for Base, 48.25× for a 50× Bonus Buy and 96.5× for a 100× Super Free Spins purchase. Do not multiply payout by mode cost again.

## Latest raw diagnostics — not final RTP

Math Simulation Validation #139 used Base 10,000 rounds, Bonus Buy 2,500 and Super Free Spins 2,500:
- Base: 5,081.112% raw RTP; average payout 50.81112× base bet; median 0.5×; raw mean/median 101.62.
- Regular Bonus Buy: 5,410.101% raw RTP; average payout 2,705.05028× base bet; median 2,088×; raw mean/median 1.30.
- Super Free Spins: 2,982.004% raw RTP; average payout 2,982.00428× base bet; median 2,440.95×; raw mean/median 1.22.

These are unweighted diagnostic samples, not final RTP or final volatility. The optimizer must reshape outcome weights and pass the pinned verifier.

## Publishing contract

The Math SDK generates index.json, per-mode LUT CSVs and JSONL/Zstandard-compressed book files. Do not hand-author outcomes. LUT payouts must match each book's payoutMultiplier exactly.

## Remaining blockers

- Complete generated-book/event parity and Q28 canonical grid-index tie-break.
- Reconcile RAVEN strip count 22 versus owner ruleset count 20 before symbol calibration.
- Separate reel-symbol calibration from the native SDK LUT outcome-weight optimizer.
- Define numeric Low/Medium/Very High volatility constraints per mode and pass all SDK/Studio risk checks.
- Full Web SDK/RGS frontend, /bet/event recovery, wallet settlement and reconnect tests.
- Implement 95% overall / 100% critical test coverage and reproducibility manifest.
- Bonus Chaser is deferred to V2 and excluded from V1.
- No final weighted RTP, books/LUT/index, RGS staging or Studio acceptance.

Pinned dependencies: Math SDK 141b4e89065ac4400769709a919259a923430c4d; Web SDK 1843d60cedb94b390e641b563f32ad64353bec5e.
