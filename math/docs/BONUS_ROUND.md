# Bonus-spin orchestration and settlement

`settle_bonus_spin` is the single-spin orchestration boundary. It accepts a completed cascade result and current bonus/feature state, and returns the next states plus the paid-round settlement.

## Explicit order of operations

1. Capture the persistent multiplier at the start of the spin.
2. Multiply the sum of all raw cascade payouts by that multiplier and apply the remaining headroom under the 50,000x round cap.
3. Count Chasers and retrigger Scatters exactly once on the final post-cascade board.
4. Add multiplier progression based on the number of winning cascade steps. This new multiplier applies to the NEXT bonus spin, not retroactively to cascades already resolved.
5. Apply Chaser spin awards and Scatter retriggers, respecting the shared 30-spin award ceiling.
6. Consume the spin just played. A retrigger on the final scheduled spin therefore leaves the bonus active.

The caller must pass the total already-awarded win for the same paid round as `previous_round_win_x`. This includes any base-game win before bonus entry and all earlier bonus-spin awards. All values are expressed in base-bet multiples.

## Boundaries

This module orchestrates one spin; the caller owns the loop and must stop when `bonus.active` becomes false. It does not draw boards or random numbers. Bonus Buy and Super Spin purchase/entry models remain separate. The multiplier progression and Chaser rules are provisional pending approval and simulation.
