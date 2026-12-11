# VIOLENT NIGHT — Custom Stake Math-File Compatibility Plan

Status: **DOCUMENTED PATH IDENTIFIED; STUDIO ACCEPTANCE UNVERIFIED; NO PRODUCTION MATH AUTHORIZED**
Branch: `feat/violent-night-clean-stake-package`
Scope: preserve the exact owner-approved V1 paytable while investigating a custom math-file pipeline that follows Stake Engine's published upload format.

## 1. Decision

Do not change any of the 77 owner-approved paytable entries. Do not patch or bypass the pinned Math SDK verifier. Investigate a custom generator and independent validator because Stake Engine explicitly documents that the Math SDK is optional and that developers may upload their own math files when they match the published format.

This is a documented file-generation route, **not proof that Studio/RGS accepts the affected 0.01× payout values**. Studio acceptance remains an unresolved release gate.

## 2. Officially documented upload contract

Stake Engine's Math File Format documentation specifies:

- `index.json` listing each mode, mode cost, game-logic file and lookup-table file.
- One headerless CSV row per game outcome, with three unsigned integer fields: simulation ID, selection weight and payout multiplier.
- One matching Zstandard-compressed JSON-lines game-logic file (`.jsonl.zst`) per mode.
- Each book row contains `id`, `events` and integer `payoutMultiplier`.
- Book payout and CSV payout must match exactly, row-for-row.
- Payout multiplier is represented in integer hundredths of base bet: `100 = 1.00×`, `25 = 0.25×`.
- The sum of LUT weights must be positive and fit in uint64.

Sources:
- https://stake-engine.com/docs/math/math-file-format
- https://stake-engine.com/docs/math/source-files/outputs
- https://stake-engine.com/docs/math/quick-start
- https://stake-engine.com/docs/faq

The docs establish the upload file representation. They do not explicitly state that every integer hundredths value will pass hosted Studio/RGS validation when the SDK verifier rejects it.

## 3. Confirmed local compatibility blockers

Pinned SDK: `engineio/math-sdk@141b4e89065ac4400769709a919259a923430c4d`.

Its `utils/rgs_verification.py::verify_lookup_format` requires positive payouts to be at least 10 and every payout to satisfy `payout % 10 == 0`. The current upstream `main` verifier was also checked and retains the same restriction.

The project's existing independent audit and rules code also currently enforce 0.10× increments:
- `math/src/violent_night/lut_audit.py` rejects LUT and book payouts where `payout % 10 != 0`.
- `math/src/violent_night/rules.py` rejects paytable amounts that are not multiples of 0.10×.

Therefore, merely generating a CSV with hundredths values is not enough. The internal V1 model and independent audit need a deliberate integer-hundredths design before any candidate output can be audited accurately. Do not silently loosen or replace these checks in this planning step.

## 4. Exact paytable representation

The owner-approved reference denomination is $0.20. The dollar payouts in `docs/OWNER_MATH_INPUTS.md` are authoritative and immutable.

For any payout, the LUT integer is the payout multiplier in hundredths of base bet. Examples:
- $0.20 at a $0.20 base bet = 1.00× = integer `100`.
- $0.15 at a $0.20 base bet = 0.75× = integer `75`.
- $0.05 at a $0.20 base bet = 0.25× = integer `25`.

This is representation of an already-approved payout, not a new payout decision. Never round these integers to multiples of 10.

Implementation should use integer hundredths as the canonical math unit end-to-end. Avoid binary floating-point conversion for payout values. All book and LUT values must be generated from the same canonical integer payout result.

## 5. Required custom pipeline architecture (design only)

Once the Studio acceptance gate and all owner inputs are satisfied, a custom pipeline may be evaluated in these stages:

1. **Outcome engine:** produce each complete V1 round outcome and frontend event sequence using the owner-approved mechanics.
2. **Canonical payout:** compute final round payout in integer hundredths, applying the approved cluster table, bonus multipliers, mode rules and max-win cap without float rounding.
3. **Book writer:** write one JSON object per line with integer `id`, `events` array and integer `payoutMultiplier`; compress using Zstandard.
4. **Initial LUT writer:** write headerless CSV rows `simulation_id,weight,payout_hundredths`, initially with positive integer weights.
5. **Index writer:** create `index.json` with exact mode names, costs, book filenames and LUT filenames.
6. **Independent validator:** validate file schemas, uint64 ranges, row count/order, exact ID and payout alignment, Zstandard readability, file-size constraints, and exact weighted RTP using integer arithmetic. It must not impose the SDK's undocumented-for-format 0.10× restriction.
7. **Weight optimizer:** only after the outcome set is valid, optimize integer weights for each mode separately while preserving every payout and outcome.
8. **Re-audit:** independently recalculate all weighted statistics from the final candidate files and retain reproducibility hashes.

This architecture is a proposal derived from the published file contract. It is not implemented or tested against Studio.

## 6. Exact RTP audit condition

For a mode with:
- (p_i): integer payout in hundredths of base bet,
- (w_i): final non-negative integer LUT weight,
- (W = \sum_i w_i),
- (c): mode cost in base-bet units,

the exact weighted RTP is:

[
RTP = \frac{\sum_i w_i p_i}{100cW}
]

Exact 96.5% requires the integer equality:

[
2\sum_i w_i p_i = 193cW
]

This must be evaluated with integer arithmetic or rational numbers, never by rounding a floating-point RTP display. Base, Regular Bonus Buy and Super Free Spins must be audited independently using their respective mode costs.

A 1,000,000-round simulation target is a candidate-outcome generation count only; it does not by itself prove exact 96.5% RTP. Exact RTP is a property of the final weighted LUT.

## 7. Gates before any implementation or upload

**Gate A — Studio compatibility:** obtain written confirmation from Stake Engine Support or a documented official validator update that the Studio/RGS accepts hundredths payout values such as 25, 75 and 125, and clarify the supported upload/validation workflow. Existing upstream issue: https://github.com/engineio/math-sdk/issues/121. Do not create a duplicate issue.

**Gate B — owner math inputs:** obtain explicit BR0 and FR0 symbol counts for all seven reels, plus approved strip ordering, Scatter spacing/adjacency constraints (if any), and deterministic seed/order. These are still TBD in `docs/OWNER_MATH_INPUTS.md`.

**Gate C — parity:** establish Python/SDK or custom-engine parity for every approved game mechanic and event trace before generating candidate books.

**Gate D — controlled non-production acceptance:** only after Gate A, use a small synthetic/non-production package with integer payouts including 25, 75 and 125, matching book rows and LUT rows, and confirm actual Studio validation outcome. Do not upload production math or use player-facing/publish actions as a test.

**Gate E — production candidate generation:** only after Gates A–D, owner inputs, and explicit calibration authorization may the team generate the planned 1,000,000-round candidate sets, optimize weights, and run final exact audits.

## 8. Explicit prohibitions

Until the gates are satisfied:
- Do not change or round the approved paytable.
- Do not patch vendor SDK files or bypass the SDK verifier.
- Do not generate production books, production LUTs, or `index.json` for upload.
- Do not invent BR0/FR0 symbol weights, reel lengths, Scatter spacing or strip ordering.
- Do not claim 96.5% RTP has been achieved.
- Do not treat local file-format conformance as proof of hosted Studio acceptance.

**Current status:** custom generation is a technically plausible, officially documented integration route. Studio acceptance for the specific hundredths payouts is unverified. No production math is authorized.
