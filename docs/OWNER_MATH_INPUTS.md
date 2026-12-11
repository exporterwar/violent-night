# VIOLENT NIGHT V1 — Owner math-input approval sheet

Status: **PAYTABLE APPROVED; REEL DISTRIBUTION AND STRIP INPUTS PENDING — NOT APPROVED FOR CALIBRATION**
Authority: `docs/OWNER_APPROVED_RULESET.md`
Scope: numeric paytable and reel-strip distribution inputs only. This sheet does not alter the approved gameplay rules and does not certify RTP.

## 1. Approval rules

- Do not use values from the legacy SDK paytable or the existing BR0/FR0 strips as defaults.
- Do not infer SKULL values from RAVEN, symbol rank, or the removed WILD.
- Do not infer reel counts from the old 95-stop strips.
- A blank, placeholder, or "TBD" is not an approval.
- The owner has approved the exact reference-derived paytable in Section 2 only; this does not approve Sections 3–5.
- No production strip generation, simulation, book generation, LUT optimization, or publishing is authorized until every required input below is completed and explicitly approved.
- Any later change to an approved value requires a new dated approval and a new calibration run.

## 2. Numeric cluster paytable — COPIED FROM USER-SUPPLIED SUGAR RUSH REFERENCE

**Paytable decision: APPROVED BY OWNER for VIOLENT NIGHT V1.** Copy only the reference paytable values; do not copy any other Sugar Rush feature or gameplay rule.

Reference denomination: **$0.20 base bet**. The dollar amounts below are the exact displayed payouts at that bet. The corresponding payout multipliers are calculated as displayed payout / $0.20. Store the multipliers in Stake's hundredths-of-base-bet representation (0.01× precision); do not round them to 0.10× increments.

Symbol mapping, in descending payout order:
- Pink orb → SKULL
- Orange heart → RAVEN
- Purple jelly → MASK
- Green star → J
- Red bear → Q
- Purple bear → K
- Orange bear → A

| Cluster size | SKULL | RAVEN | MASK | J | Q | K | A |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 5 | $0.20 (1.00×) | $0.15 (0.75×) | $0.10 (0.50×) | $0.08 (0.40×) | $0.06 (0.30×) | $0.05 (0.25×) | $0.04 (0.20×) |
| 6 | $0.30 (1.50×) | $0.20 (1.00×) | $0.15 (0.75×) | $0.10 (0.50×) | $0.08 (0.40×) | $0.06 (0.30×) | $0.05 (0.25×) |
| 7 | $0.35 (1.75×) | $0.25 (1.25×) | $0.20 (1.00×) | $0.15 (0.75×) | $0.10 (0.50×) | $0.08 (0.40×) | $0.06 (0.30×) |
| 8 | $0.40 (2.00×) | $0.30 (1.50×) | $0.25 (1.25×) | $0.20 (1.00×) | $0.15 (0.75×) | $0.10 (0.50×) | $0.08 (0.40×) |
| 9 | $0.50 (2.50×) | $0.40 (2.00×) | $0.30 (1.50×) | $0.25 (1.25×) | $0.20 (1.00×) | $0.15 (0.75×) | $0.10 (0.50×) |
| 10 | $1.00 (5.00×) | $0.80 (4.00×) | $0.60 (3.00×) | $0.40 (2.00×) | $0.30 (1.50×) | $0.25 (1.25×) | $0.20 (1.00×) |
| 11 | $1.50 (7.50×) | $1.20 (6.00×) | $0.90 (4.50×) | $0.60 (3.00×) | $0.50 (2.50×) | $0.40 (2.00×) | $0.30 (1.50×) |
| 12 | $3.00 (15.00×) | $2.50 (12.50×) | $2.00 (10.00×) | $1.00 (5.00×) | $0.70 (3.50×) | $0.60 (3.00×) | $0.50 (2.50×) |
| 13 | $7.00 (35.00×) | $6.00 (30.00×) | $4.00 (20.00×) | $2.00 (10.00×) | $1.60 (8.00×) | $1.20 (6.00×) | $1.00 (5.00×) |
| 14 | $14.00 (70.00×) | $12.00 (60.00×) | $8.00 (40.00×) | $4.00 (20.00×) | $3.00 (15.00×) | $2.40 (12.00×) | $2.00 (10.00×) |
| 15+ | $30.00 (150.00×) | $20.00 (100.00×) | $12.00 (60.00×) | $8.00 (40.00×) | $6.00 (30.00×) | $5.00 (25.00×) | $4.00 (20.00×) |

All cluster sizes 15 through 49 use the single 15+ tier. No interpolation or extra tiers are permitted.

Paytable-only scope:
- Copy the payout table and symbol mapping above, nothing else from Sugar Rush.
- Do not copy its multiplier-spots feature, Super Scatter, free-spin awards, special bets, bonus-buy prices, or any other mechanic.
- Keep all already-approved VIOLENT NIGHT gameplay rules unchanged.
- The $0.20 reference bet is the denomination used to transcribe/normalize this table. The owner separately approved a $0.10 USD minimum base bet on 2026-12-11. The paytable multipliers remain anchored to the $0.20 reference denomination and scale proportionally with the selected base bet; at a $0.10 bet, the dollar payout for the same multiplier is half the $0.20 reference payout.

Validation before this paytable can be used in production:
- Each symbol has exactly 11 payout tiers: sizes 5–14 and 15+.
- Each multiplier equals the displayed USD payout divided by $0.20 and is exactly representable to two decimal places.
- SKULL payout is above RAVEN, followed by MASK, J, Q, K, A.
- SCATTER has no payout entry; no WILD or CHASER payout entry exists.
- This paytable decision does not approve BR0/FR0 distributions or strip ordering, and does not certify 96.5% RTP.

## 2A. Stake SDK compatibility blocker — do not bypass

The exact owner-approved reference paytable above is **not fully compatible with the pinned Math SDK's current RGS pre-upload verifier**.

Pinned source: `engineio/math-sdk@141b4e89065ac4400769709a919259a923430c4d`, `utils/rgs_verification.py`, function `verify_lookup_format`. It asserts that every non-zero payout is an integer and that every payout is divisible by 10. The file format stores payouts in hundredths of base bet, but this pinned verifier accepts only 0.10× increments.

At the $0.20 reference bet, 12 of the 77 approved symbol/cluster entries normalize to 0.25×, 0.75×, 1.25× or 1.75× and would fail that verifier. The other 65 entries satisfy the 0.10× increment check. This is a real conflict between the exact copied reference values and the pinned SDK validation—not a reason to silently round or alter the table.

**Owner decision required before implementation/calibration:**
- Option A: preserve the exact copied table, accepting that the pinned SDK verifier will reject affected payouts unless an officially supported alternative is confirmed.
- Option B: approve a revised table with every multiplier in 0.10× increments. This changes the reference payouts and must be explicitly approved by the owner.
- Do not edit the paytable, patch/bypass the SDK verifier, generate production books/LUTs, or reopen calibration until this conflict is resolved. The 96.5% RTP target remains unverified.

## 2B. Upstream compatibility clarification status — researched 2026-12-11

Official documentation and source review found a documented precision discrepancy:
- Stake Engine Math File Format says payout multipliers are integer hundredths of base bet (100 = 1×, 20 = 0.2×): https://stake-engine.com/docs/math/math-file-format
- Stake Engine FAQ says lookup-table payout multipliers may have up to 2 decimals (example 0.55): https://stake-engine.com/docs/faq
- Pinned SDK verifier at `engineio/math-sdk@141b4e89065ac4400769709a919259a923430c4d` rejects positive payouts below 10 and requires `payout % 10 == 0`.
- Current upstream `engineio/math-sdk` `main` verifier was checked on 2026-12-11 and retains the same positive-minimum and multiple-of-10 assertions. Therefore changing only our SDK pin to current main does not resolve this.
- An existing open upstream issue already asks this exact question: https://github.com/engineio/math-sdk/issues/121 — “Clarification: payoutMultiplier precision versus validator increments of 10”. It was opened 2026-10-01 and had zero comments at the time checked. Do not create a duplicate issue or claim an official answer exists.

**Current safe conclusion:** Studio's public file-format/FAQ wording supports 0.01× representation, but the SDK's local pre-upload verifier is stricter. This does not prove that Studio will accept a submitted package containing 0.01× payouts, nor that a package rejected by the local verifier is publishable. No official confirmation or successful Studio upload evidence is available in this project.

**Required next gate:** obtain a response from Stake Engine support/community on issue #121 or an official documented validator update, then run a controlled non-production validation only if authorized. Preserve the exact copied paytable; do not round, scale, bypass the verifier, patch vendor SDK code, or create production LUTs as a workaround. Calibration remains blocked until the supported path is established.

## 3. BR0 starting reel-stop counts — owner input required

Provide integer counts for each of the eight approved symbols on each of seven reels. The count total for each reel defines that reel's strip length. A zero count must be explicitly approved if a symbol is intentionally absent from that reel.

| BR0 reel | A | K | Q | J | MASK | RAVEN | SKULL | SCATTER | Total stops |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | TBD | TBD | TBD | TBD | TBD | TBD | TBD | TBD | TBD |
| 2 | TBD | TBD | TBD | TBD | TBD | TBD | TBD | TBD | TBD |
| 3 | TBD | TBD | TBD | TBD | TBD | TBD | TBD | TBD | TBD |
| 4 | TBD | TBD | TBD | TBD | TBD | TBD | TBD | TBD | TBD |
| 5 | TBD | TBD | TBD | TBD | TBD | TBD | TBD | TBD | TBD |
| 6 | TBD | TBD | TBD | TBD | TBD | TBD | TBD | TBD | TBD |
| 7 | TBD | TBD | TBD | TBD | TBD | TBD | TBD | TBD | TBD |

## 4. FR0 starting reel-stop counts — owner input required

Free Spins have a separate distribution and must be approved independently of Base Game.

| FR0 reel | A | K | Q | J | MASK | RAVEN | SKULL | SCATTER | Total stops |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | TBD | TBD | TBD | TBD | TBD | TBD | TBD | TBD | TBD |
| 2 | TBD | TBD | TBD | TBD | TBD | TBD | TBD | TBD | TBD |
| 3 | TBD | TBD | TBD | TBD | TBD | TBD | TBD | TBD | TBD |
| 4 | TBD | TBD | TBD | TBD | TBD | TBD | TBD | TBD | TBD |
| 5 | TBD | TBD | TBD | TBD | TBD | TBD | TBD | TBD | TBD |
| 6 | TBD | TBD | TBD | TBD | TBD | TBD | TBD | TBD | TBD |
| 7 | TBD | TBD | TBD | TBD | TBD | TBD | TBD | TBD | TBD |

## 5. Strip construction decisions — owner input required

Counts alone do not define stop order. Confirm the following before a deterministic strip can be built:

- BR0 strip ordering method / approved ordering constraints: **PENDING**
- FR0 strip ordering method / approved ordering constraints: **PENDING**
- Whether any specific symbol adjacency or spacing constraints are required: **PENDING**
- Deterministic generation seed or approved fixed ordering: **PENDING**
- Approval of the generated ordered strips and their SHA-256 hashes after review: **PENDING**

No scatter spacing or adjacency rule is assumed by this sheet.

## 6. Approval record

- Approver: **PENDING**
- Approval date (UTC): **PENDING**
- Approved paytable version / identifier: **V1-SUGAR-RUSH-PAYTABLE-COPY-0.20 — approved in this sheet**
- Minimum base bet: **$0.10 USD — explicitly approved by owner on 2026-12-11**
- Approved BR0 distribution version / identifier: **PENDING**
- Approved FR0 distribution version / identifier: **PENDING**
- Explicit approval statement covering Section 2 (paytable only): **APPROVED**
- Explicit approval statement covering Sections 3–5 (BR0/FR0 counts and strip construction): **PENDING**

## 7. Post-approval validation gates

After explicit approval, and not before:

1. Validate each reel has seven columns, positive strip length, only the eight approved symbols, and exact per-symbol counts.
2. Validate generated strips against approved counts and ordered-strip hashes.
3. Remove all WILD-era SDK fixtures and runtime assumptions; verify no WILD code remains in V1 assets.
4. Re-run pinned SDK runtime compatibility and Python/SDK parity tests.
5. Only after parity passes, generate candidate books for each paid mode.
6. Optimize Base, Regular Bonus Buy, and Super Free Spins independently.
7. Independently verify each final weighted LUT with integer arithmetic against its mode cost and the 96.5% target.
8. Preserve all source hashes, SDK pin, seeds, run parameters, books, LUTs, optimizer logs, and audit outputs.

**Current decision:** Section 2 paytable and symbol mapping are approved as an exact copy of the user-supplied reference at a $0.20 reference bet. The minimum base bet is separately approved at $0.10 USD (2026-12-11); this does not change the paytable multipliers or reference payout values. BR0/FR0 counts and strip-ordering inputs remain unapproved. The calibration gate must remain closed.
