# VIOLENT NIGHT — Owner-approved V1 ruleset

Status: owner-approved gameplay decisions consolidated on 2026-12-10; symbol-inventory amendment recorded 2026-12-11.
Scope: gameplay specification only. This document is authoritative over older provisional notes where they conflict. It does not certify math, RTP, SDK compatibility, or publishing readiness.

## 1. Game and board

- Game title: VIOLENT NIGHT.
- 7 columns × 7 rows; 49 cells.
- Cluster Pays; minimum cluster size 5.
- Orthogonal adjacency only (up/down/left/right); diagonals do not connect.
- All qualifying clusters on a board evaluation are evaluated together and their winning positions are removed simultaneously.
- After removal, survivors fall downward and new symbols refill from the top.
- Continue cascades until the board has no winning cluster. No arbitrary cascade-count cap.
- Calculate payouts from the board before removal.
- Multiple clusters in one evaluation are separate connection events for multiplier progression; process their connection payouts from lowest base payout to highest, while removing all winning positions simultaneously.
- Deterministic connection tie-break uses the canonical row-major grid index (0-based: row × 7 + column); sort each connection's positions by this index before lexicographical comparison.
- Free Spins use the same cascade mechanics.

## 2. Symbol inventory

Exactly eight symbol types:
- Paying: A, K, Q, J, MASK, RAVEN, SKULL.
- Feature: SCATTER only.
- WILD is removed from V1 and must not appear in gameplay, reels, paytables, math files, books, LUTs or frontend controls.
- SKULL is a normal paying symbol; it does not substitute for other symbols and has no Wild behavior.
- SCATTER does not pay.
- No CHASER symbol exists. Bonus Chaser is deferred to V2 and is not part of V1.
- Scatters are generated as part of the weighted symbol distribution; there is no fixed number per 7×7 board.
- SKULL is the highest-paying symbol and ranks above RAVEN. The exact 11-tier payout schedule for all seven paying symbols is owner-approved at the $0.20 reference bet in `docs/OWNER_MATH_INPUTS.md`; preserve it exactly. BR0/FR0 symbol counts and reel weights remain unapproved and must not be inferred or copied from legacy WILD-era data.
- Existing six-symbol paytable and all WILD-era reel weights/strips are stale for the amended inventory and must be rebuilt.

## 3. Natural Bonus

- In one Base Game spin, count unique Scatter symbols appearing on the initial board and across all cascades.
- A Scatter symbol counts once only, even if it remains present across multiple cascades.
- If 4 or more unique Scatters are collected during that spin, award exactly 10 Free Spins.
- Scatter count resets to zero at the start of every new Base Game spin.
- Complete all winning cascades before evaluating the Natural Bonus trigger.
- V1 has no Chaser feature; Natural Bonus is the only Scatter-triggered feature in Base Game.
- On trigger, leave the final Base Game board visible for the transition; Free Spins begin on a fresh random 7×7 board.
- A previous Bonus Buy purchase does not disable Natural Bonus eligibility in later Base Game rounds.
- When both cluster wins and the Scatter threshold occur, all cascades and payouts complete first, then Free Spins trigger.

## 4. Free Spins and retriggers

- Natural Bonus: 10 Free Spins.
- Regular Bonus Buy: 50× base bet, awards 10 Free Spins.
- Super Free Spins Bonus Buy: 100× base bet, awards 10 Free Spins.
- Free Spins counter decrements when a Free Spin starts.
- A Free Spin is settled only after its full cascade sequence and retrigger processing.
- Retrigger condition: 3 or more unique Scatters in the completed Free Spin's initial board plus all its cascades.
- Each qualifying Free Spin awards +5 Free Spins after its full cascade chain has completed.
- Maximum 3 retriggers per Bonus round (maximum 15 additional Free Spins).
- Retrigger counter resets for each new Bonus round.
- Scatters persist on the board through cascades and retrigger processing. Only symbols in winning clusters are removed and refilled; Scatter positions remain unchanged unless the next spin starts.
- Scatter symbols are counted once per unique symbol across the initial board and all cascade refills, even while they remain visible through multiple cascade evaluations.

- A bonus ends only after no Free Spins remain and the final spin's cascades/retrigger processing have completed.

## 5. Bonus multiplier progression

Natural Bonus and Regular Bonus Buy:
- Start at 1× (blank).
- First winning connection pays at 1×.
- Second winning connection pays at 2×.
- Each subsequent winning connection doubles: 2×, 4×, 8× ... up to 512×.
- At 512×, remain at 512× while further winning connections continue.
- Multiplier applies only to the relevant connection payout; no retroactive recalculation.
- Multiplier and connection progression carry through retriggers; no multiplier reset occurs.

Super Free Spins Bonus Buy:
- Starts at 2×.
- First winning connection pays at 2×.
- Each subsequent winning connection doubles to 512×.
- Multiplier carries between Free Spins and across retriggers; it does not reset on retrigger.

## 6. Bonus Chaser — V2 deferred

- Bonus Chaser is not part of V1 and is excluded from all V1 paid modes, books, LUTs and frontend controls.
- The previously explored 4× purchase, activation connection, player-controlled stop and 10,000× feature cap are not V1 rules.
- The feature is deferred to V2 because its player-controlled continuation/stop does not fit the current single, precomputed, stateless RGS round contract without a separately approved design.
- Do not implement, price, simulate as a V1 paid mode, or publish Bonus Chaser until Stake Engine/RGS support and the V2 round-accounting model are verified.
- Overall V1 game max-win cap remains 50,000× base bet.

## 7. Max win and target RTP

- Overall game max win: 50,000× base bet.
- Target RTP: 96.5%. This is a target, not an achieved result. Each paid mode must be independently calibrated and verified against current Stake Engine acceptance rules.
- The exact numeric cluster paytable is owner-approved in `docs/OWNER_MATH_INPUTS.md`. BR0/FR0 reel distributions and symbol weights are not approved. Do not claim approved RTP or final balancing based on the paytable alone.

## 8. Implementation and publishing constraints

- Python diagnostic math and Stake Engine SDK-native game logic must implement the same approved rules.
- Stake Engine publication uses one index.json plus per-mode lookup-table CSV and JSONL/JSONL.ZST book files. LUT payouts use integer hundredths of base bet and must exactly match each book's payoutMultiplier; the pinned SDK local verifier's 0.10× increment restriction conflicts with some approved values, and hosted Studio/RGS acceptance is pending confirmation.
- Bonus Chaser is deferred to V2 and is not part of V1 code, math, frontend, paid modes or publishing files.
- No sample-game paytable, reel strips, RTP, quotas, or special mechanics may be copied into VIOLENT NIGHT.
- Do not claim production readiness, RTP certification, exact rare-event probability, Studio acceptance, or RGS staging success without recorded reproducible evidence.
