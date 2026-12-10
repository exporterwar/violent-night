# VIOLENT NIGHT — Owner-approved V1 ruleset

Status: owner-approved gameplay decisions consolidated on 2026-12-10.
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
- Free Spins use the same cascade mechanics.

## 2. Symbol inventory

Exactly eight symbol types:
- Paying: A, K, Q, J, MASK, RAVEN.
- Feature: WILD, SCATTER.
- No CHASER symbol exists. Bonus Chaser is a separately purchased feature.
- WILD substitutes for all six paying symbols, but never Scatter; it has no standalone payout.
- A Wild position may contribute to only one winning cluster in a board evaluation.
- Scatter does not pay and is not substituted by Wild.
- Scatters are generated as part of the weighted symbol distribution; there is no fixed number per 7×7 board.
- Provisional starting weights: A 10, K 12, Q 14, J 16, MASK 18, RAVEN 20, WILD 3, SCATTER 2 (sum 95). These are not RTP-calibrated or final certified probabilities.

## 3. Natural Bonus

- In one Base Game spin, count unique Scatter symbols appearing on the initial board and across all cascades.
- A Scatter symbol counts once only, even if it remains present across multiple cascades.
- If 4 or more unique Scatters are collected during that spin, award exactly 10 Free Spins.
- Scatter count resets to zero at the start of every new Base Game spin.
- Complete all winning cascades before evaluating the Natural Bonus trigger.
- If the same spin contains a Natural Bonus trigger and a Chaser feature condition, Natural Bonus has priority.
- On trigger, leave the final Base Game board visible for the transition; Free Spins begin on a fresh random 7×7 board.
- A previous Bonus Buy or Chaser purchase does not disable Natural Bonus eligibility in later Base Game rounds.
- When both cluster wins and the Scatter threshold occur, all cascades and payouts complete first, then Free Spins trigger.

## 4. Free Spins and retriggers

- Natural Bonus: 10 Free Spins.
- Regular Bonus Buy: 50× base bet, awards 10 Free Spins.
- Super Free Spins Bonus Buy: 100× base bet, awards 10 Free Spins.
- Free Spins counter decrements when a Free Spin starts.
- A Free Spin is settled only after its full cascade sequence and retrigger processing.
- Retrigger condition: exactly 3 or exactly 4 unique Scatters in the completed Free Spin's initial board plus all its cascades.
- Each qualifying Free Spin awards +5 Free Spins after its full cascade chain has completed.
- Maximum 3 retriggers per Bonus round (maximum 15 additional Free Spins).
- Retrigger counter resets for each new Bonus round.
- Scatters persist on the board through cascades and retrigger processing. Only symbols in winning clusters are removed and refilled; Scatter positions remain unchanged unless the next spin starts.
- Scatter symbols are counted once per unique symbol across the initial board and all cascade refills, even while they remain visible through multiple cascade evaluations.
- 5 or more Scatters do not qualify for a Free Spins retrigger.
- A bonus ends only after no Free Spins remain and the final spin's cascades/retrigger processing have completed.

## 5. Bonus multiplier progression

Natural Bonus and Regular Bonus Buy:
- Start at 1× (blank).
- First winning connection is activation-only and pays no multiplier payout.
- Second winning connection pays at 2×.
- Each subsequent winning connection doubles: 2×, 4×, 8× ... up to 512×.
- At 512×, remain at 512× while further winning connections continue.
- Multiplier applies only to the relevant connection payout; no retroactive recalculation.
- Multiplier resets to 1× after a retrigger.

Super Free Spins Bonus Buy:
- Starts at 2×.
- First winning connection pays at 2×.
- Each subsequent winning connection doubles to 512×.
- Multiplier carries between Free Spins and across retriggers; it does not reset on retrigger.

## 6. Bonus Chaser

- Bonus Chaser is a separately purchased feature costing 4× base bet.
- It is not a symbol and has no symbol collection mechanic.
- Available only in Base Game when no Bonus/Free Spins feature is active.
- Purchase starts immediately on a fresh random 7×7 board.
- First winning connection is activation-only; second winning connection starts at 2×; subsequent winning connections double up to 512×.
- Chaser remains active until the player disables it, or the feature reaches its separate 10,000× base-bet winning-payout cap.
- A no-win board does not automatically disable Chaser.
- Disable request settles the current cascade and any eligible payout first, then immediately returns to Base Game.
- Disable/re-entry starts a new Chaser purchase with a fresh 1× state and zeroed connection counter.
- Immediate re-entry after disabling is allowed.
- If Natural Bonus qualifies while Chaser is active, Natural Bonus interrupts Chaser; Chaser state/multiplier is discarded and 10 Natural Free Spins begin on a fresh board.
- Chaser's 10,000× cap counts Chaser winning payouts only; the 4× purchase cost is excluded. If a payout exceeds remaining cap, award only the remaining amount and end Chaser.
- Overall game max-win cap remains 50,000× base bet.

## 7. Max win and target RTP

- Overall game max win: 50,000× base bet.
- Chaser separate cap: 10,000× base bet in Chaser winning payouts.
- Target RTP: 96.5%. This is a target, not an achieved result. Each paid mode must be independently calibrated and verified against current Stake Engine acceptance rules.
- Paytable values and symbol weights currently in the repository are provisional starting values only; do not claim approved RTP or final balancing based on them.

## 8. Implementation and publishing constraints

- Python diagnostic math and Stake Engine SDK-native game logic must implement the same approved rules.
- Stake Engine publication uses one index.json plus per-mode lookup-table CSV and JSONL/JSONL.ZST book files. LUT values are unsigned integer hundredths of base bet and must exactly match each book's payoutMultiplier; mode RTP is expected payout divided by mode cost.
- A user-controlled Chaser disable action is interactive. Do not pretend it is a normal fixed precomputed outcome mode unless the pinned SDK/RGS contract demonstrates how the player's stop decision is represented and priced. This is a production blocker requiring an SDK/RGS-supported design.
- No sample-game paytable, reel strips, RTP, quotas, or special mechanics may be copied into VIOLENT NIGHT.
- Do not claim production readiness, RTP certification, exact rare-event probability, Studio acceptance, or RGS staging success without recorded reproducible evidence.
