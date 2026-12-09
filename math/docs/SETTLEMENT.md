# Paid-mode settlement

All wager and win values are expressed as multiples of the base bet.

## Locked and unresolved costs
- Base spin costs 1x.
- Bonus Buy costs 100x (locked).
- Super Spin 1 and Super Spin 2 purchase costs are not approved. The 32x and
  128x values are starting multipliers, not prices. The API requires explicit
  prices and raises an error if they are missing.

## Settlement behavior
- Raw cascade payout is multiplied by the active feature multiplier.
- Award is limited by remaining headroom under the 50,000x cumulative round cap.
- Callers must pass previously awarded round wins to prevent each bonus spin
  from independently resetting the cap.
- Base and feature payouts use the same base-bet x accounting unit.

## Integration requirements still open
- Define when a bonus multiplier increments relative to each cascade payout.
  Current feature model increments after a completed bonus spin.
- Connect bonus round lifecycle and carry cumulative awarded wins across all spins.
- Define Bonus Buy feature outcome and Super Spin board/multiplier mechanics.
- Decide whether mode RTP is measured against purchase cost and how the RGS
  represents the paid mode.
- These primitives do not establish theoretical RTP or SDK compatibility.
