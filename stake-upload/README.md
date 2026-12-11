# Stake Engine upload workspace

**Status: NOT PUBLISHABLE.**

This workspace is the canonical Stake Engine upload candidate for VIOLENT NIGHT V1. Current branch: `feat/violent-night-clean-stake-package`. Pinned Math SDK: `engineio/math-sdk@141b4e89065ac4400769709a919259a923430c4d`; pinned Web SDK: `engineio/web-sdk@1843d60cedb94b390e641b563f32ad64353bec5e`.

## Current owner-approved V1 inventory

Exactly eight symbol types:
- Paying: A, K, Q, J, MASK, RAVEN, SKULL.
- Feature only: S / SCATTER (non-paying).
- WILD is removed. Bonus Chaser is deferred to V2.

The owner-approved ruleset leaves all seven paying-symbol numeric tiers and reel-stop weights unspecified. The six original symbol tiers and the SKULL values in `game_config.py` are stale/unapproved placeholders, not design decisions. Python `DEFAULT_RULES` now has an empty paytable and refuses every winning paying cluster until approved tiers are supplied. Do not use any existing values for calibrated simulation or publishing.

## Current validation status

- **Latest recorded pinned SDK runtime:** Actions #247 failed. The real Base Game round fails during board generation with `ValueError: Symbol 'W' is not registered`.
- Earlier Actions #245 reproduced the same legacy WILD symbol failure.
- Python Math Engine Tests run `48790336353` passed 102 unit tests, including synthetic exact-LUT audit tests and no-WILD/unapproved-paytable guards. Math Simulation Validation run `48790336417` passed all three jobs with paid-mode diagnostics explicitly skipped by the calibration gate. The independent audit tool is ready to check future LUT/book files; no production math artifacts exist yet. Earlier Actions #196 passed against pre-amendment Wild-era SDK code and is not valid runtime evidence for amended V1.
- Current BR0 and FR0 are legacy 95-stop strips. Each reel has A=10, K=12, Q=14, J=16, MASK=18, RAVEN=20, W=3, S=2, SKULL=0. They are incompatible with V1.
- Python rules/evaluator now enforce the approved seven-paying-symbol plus Scatter inventory; WILD is rejected, and every winning paying cluster fails closed until numeric tiers are approved. Python reel loading rejects legacy BR0/FR0 strips. Bonus Chaser and legacy Super Spin modes have been removed from V1 math/paid-mode simulation. The canonical SDK package still contains legacy strips and unapproved numeric payout placeholders.
- No current V1 production books, optimized LUTs or `index.json` have been generated and verified.
- Target RTP is 96.5%; no mode currently has a verified final weighted RTP. Do not claim RTP certification or publishing readiness.

## RTP and Stake Engine file contract

Stake Engine's final mode RTP is the weighted expected payout divided by the mode cost. For each mode:

```
RTP = sum(weight_i * payout_i_in_hundredths)
      / (100 * mode_cost * sum(weight_i))
```

The target condition for exact 96.5% is checked with integer arithmetic:

```
2 * sum(weight_i * payout_i_in_hundredths)
    == 193 * mode_cost * sum(weight_i)
```

Mode costs and target expected payouts:
- Base: cost 1×; expected payout 0.965× base bet.
- Regular Bonus Buy: cost 50×; expected payout 48.25× base bet.
- Super Free Spins: cost 100×; expected payout 96.5× base bet.

The LUT selection weights are separate from reel-strip symbol weights. They determine the RGS probability of selecting each complete precomputed outcome. The book's `payoutMultiplier` must exactly match the corresponding LUT payout, row-for-row. Payout values are integer hundredths of base bet; the publishing verifier requires 0.10× increments. Weight sums must fit uint64.

Stake Engine's documented RTP acceptance interval is 96.0%–96.7% per mode. All three modes must be independently checked. Exact LUT RTP does not by itself prove that the simulated books faithfully represent the intended reel game; symbol inventory, Python/SDK parity and generation reproducibility are separate gates.

## Calibration and generation gate

See `docs/MATH_CALIBRATION_PLAN.md` for the detailed, source-grounded calibration procedure and exact integer RTP constraints.

The intended 10,000,000 paid-round book-generation configuration per mode remains gated. Do not enable simulation/book generation or optimization until:
1. Owner-approved SKULL paytable tiers and BR0/FR0 symbol counts exist.
2. All reels contain only the eight V1 symbols; no WILD remains.
3. Python and pinned SDK gameplay/parity tests pass.
4. Scatter lifecycle, multiplier ordering, retriggers and max-win behavior pass edge-case and seeded parity tests.

## Publishing artifacts

The Math SDK generates `index.json`, one lookup-table CSV per mode and JSONL/Zstandard-compressed book files. Do not hand-author outcomes. Run the pinned SDK format verifier and independently check the weighted integer RTP equation and exact book/LUT payout equality before any upload.

No books, optimized LUTs, RGS staging, wallet-settlement acceptance or Studio approval are currently evidenced.
