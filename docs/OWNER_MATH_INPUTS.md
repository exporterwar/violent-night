# VIOLENT NIGHT V1 — Owner math-input approval sheet

Status: **PENDING OWNER INPUT — NOT APPROVED FOR CALIBRATION**
Authority: `docs/OWNER_APPROVED_RULESET.md`
Scope: numeric paytable and reel-strip distribution inputs only. This sheet does not alter the approved gameplay rules and does not certify RTP.

## 1. Approval rules

- Do not use values from the legacy SDK paytable or the existing BR0/FR0 strips as defaults.
- Do not infer SKULL values from RAVEN, symbol rank, or the removed WILD.
- Do not infer reel counts from the old 95-stop strips.
- A blank, placeholder, or "TBD" is not an approval.
- No production strip generation, simulation, book generation, LUT optimization, or publishing is authorized until every required input below is completed and explicitly approved.
- Any later change to an approved value requires a new dated approval and a new calibration run.

## 2. Numeric cluster paytable — owner input required

Gameplay rules already approved: seven paying symbols; minimum cluster size 5; SKULL ranks above RAVEN; SCATTER does not pay; no WILD substitution.

For each paying symbol, supply a complete tier schedule covering every cluster size from 5 through 49 without gaps or overlaps. Each tier must specify an inclusive minimum size, inclusive maximum size, and payout in base-bet multiples. The Stake publishing format requires payouts in 0.10× increments; confirm values are representable in that format.

| Paying symbol | Tier schedule (cluster-size range → payout ×) | Owner approval |
|---|---|---|
| A | PENDING | PENDING |
| K | PENDING | PENDING |
| Q | PENDING | PENDING |
| J | PENDING | PENDING |
| MASK | PENDING | PENDING |
| RAVEN | PENDING | PENDING |
| SKULL | PENDING — must rank above RAVEN | PENDING |

Required validation before acceptance:
- Every cluster size 5–49 maps to exactly one payout for each paying symbol.
- Payouts are non-negative and valid in Stake's integer-hundredths representation.
- The SKULL schedule ranks above RAVEN as specified by the owner; do not assume a particular numeric ratio.
- SCATTER has no payout entry.
- No WILD or CHASER payout entry exists.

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
- Approved paytable version / identifier: **PENDING**
- Approved BR0 distribution version / identifier: **PENDING**
- Approved FR0 distribution version / identifier: **PENDING**
- Explicit approval statement covering Sections 2–5: **PENDING**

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

**Current decision:** all numeric paytable tiers, BR0/FR0 counts, and strip-ordering inputs remain unapproved. The calibration gate must remain closed.
