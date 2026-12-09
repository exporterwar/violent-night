# VIOLENT NIGHT Bonus feature progression

Status: provisional engineering defaults; not commercially approved or RTP-calibrated.

## Implemented provisional model
- Bonus entry starts at 2x (the starting multiplier is a locked product parameter).
- Each winning cascade during a bonus spin adds +1x to the persistent bonus multiplier.
- Chasers are counted once from the completed bonus-spin board.
- Every 5 collected Chasers awards 3 additional bonus spins.
- Chaser awards respect the 30 total-spin award ceiling.
- Chaser collection remainder carries between bonus spins.
- The multiplier and Chaser counter are separate feature state and must be initialized at bonus entry.

## Important boundaries
- The multiplier increment, Chaser threshold, Chaser spin award, and 30-spin ceiling are provisional.
- This module does not yet multiply cascade payouts, settle a complete bonus round, or integrate with SDK book events.
- The caller must pass the actual number of winning cascades and Chasers from the resolved bonus-spin board exactly once.
- No Chaser collection occurs outside an active bonus.
- A full end-to-end bonus settlement and simulation are still required before RTP claims.
