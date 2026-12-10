# Stake Engine upload workspace

**Current state: NOT PUBLISHABLE.** The canonical Math SDK candidate is stake-upload/math-sdk/games/violent_night/. Latest verified evidence: Python Math Engine Tests #164 passed 88 tests; Math Simulation Validation #136 passed Base, Bonus Buy and Super Free Spins diagnostic jobs; pinned SDK Runtime #194 passed with 41 adapter/config/parity tests. Q15 and Q23 are implemented and regression-tested: all bonus retriggers preserve multiplier progression, and 3+ unique Scatters award +5 Free Spins, up to three retriggers.

The exact 96.5% theoretical RTP has not been verified from final weighted LUTs. Raw simulation diagnostics are not final RTP. No production books, LUTs or index.json have been generated or uploaded. Full Web SDK/RGS staging and Studio validation remain pending.

## Workspace layout

- math-sdk/games/violent_night/ — canonical Stake Math SDK candidate.
- spec/OWNER_APPROVED_RULESET.md — current owner-approved V1 rules.
- web-sdk/ — pinned Web SDK event contract and targeted retrigger-handler guidance; not a complete app.
- VALIDATION_STATUS.md — exact CI evidence and outstanding release gates.

## Optimization and RTP

Stake Engine's exact theoretical mode RTP is the weighted mean payout from the final mode LUT divided by that mode's cost multiplier. For each outcome i, use its integer LUT weight w_i and payout multiplier p_i expressed in base-bet units:

    RTP(mode) = (sum(w_i * p_i) / sum(w_i)) / mode_cost

The RGS debit is base bet × mode cost. At 96.5% target, the expected weighted payout is 0.965× for Base, 48.25× for a 50× Bonus Buy, and 96.5× for a 100× Super Free Spins purchase. Do not multiply the payout by mode cost again.

- game_optimization.py declares target conditions for Base, Regular Bonus Buy and Super Free Spins.
- The pinned SDK verify_optimization_input validation passes.
- The optimizer has not produced an accepted weighted LUT; 96.5% remains unverified.
- run.py contains the gated create-books → optimize → regenerate-configs → RGS-verification pipeline.
- SDK_RULES_PARITY_VERIFIED remains False. Do not bypass this gate.

## Publishing contract

The Math SDK must generate library/publish_files/index.json, one LUT CSV per published mode, and corresponding JSONL/Zstandard-compressed JSONL book files. Do not hand-author or fabricate generated outcomes. LUT payouts must match each book's payoutMultiplier exactly.

The frontend upload must be a complete production build with index.html at the root and relative assets. The current client demo is not an RGS frontend.

## Remaining blockers

- Complete generated-book/event parity and Q28 canonical grid-index tie-break.
- Set the approved 10M paid-round target for all three modes; current run.py has 10M Base but 1M per Bonus Buy mode.
- Separate reel-symbol calibration from the native SDK LUT outcome-weight optimizer; reconcile RAVEN strip count 22 versus owner ruleset count 20.
- Define numeric Low/Medium/Very High volatility constraints per mode and satisfy all pinned SDK/Studio risk checks.
- Full Web SDK app build, typed event playback, RGS /bet/event recovery, wallet settlement and reconnect tests.
- Confirm provider/Studio bet-mode key and mode costs.
- Bonus Chaser is deferred to V2 and excluded from V1 paid modes, math, frontend and publishing.
- No final weighted RTP, books/LUTs/index, RGS staging or Studio acceptance.

Pinned dependencies: Math SDK 141b4e89065ac4400769709a919259a923430c4d; Web SDK 1843d60cedb94b390e641b563f32ad64353bec5e.
