# VIOLENT NIGHT Bonus feature progression

Status: mixed — owner-approved entry/retrigger awards are recorded below; multiplier progression and legacy Chaser-symbol collection remain provisional.

## Owner-confirmed rules
- Natural trigger: 4 Scatters award 10 Free Spins.
- Bonus Buy: 100× Base Bet awards 10 Free Spins.
- Bonus Chaser: 4× Base Bet awards 10 Free Spins.
- During Free Spins, if 3 or more Scatters appear on a spin, award exactly 5 extra Free Spins for that spin, regardless of the Scatter count (3, 6, 9, etc.). At most one +5 retrigger award per completed Free Spin.

## Provisional code behavior — not approved
- Bonus entry starts at 2×; scope and progression are not fully specified.
- Each winning cascade currently adds +1× to the persistent bonus multiplier.
- The legacy module counts Chaser symbols on the completed bonus-spin board; every 5 collected Chasers currently awards 3 additional spins.
- The legacy Chaser counter carries its remainder and uses a 30-spin award ceiling.

These legacy Chaser-symbol rules are not the paid Bonus Chaser purchase rule and must not be treated as approved. Python and SDK tests still cover this legacy behavior and need revision before the new paid mode can be considered implemented.

## Remaining implementation decisions
- Define Scatter counting window: per final post-cascade board or cumulative across cascades.
- Confirmed: multiple groups on the same board do not stack; 3, 6, 9 or more Scatters still award exactly 5 extra Free Spins for that completed spin.
- Define maximum Free Spins and whether the cap is shared by natural, Bonus Buy and Bonus Chaser entries.
- Define bonus multiplier progression, reset and payout scope.
- Define the Bonus Chaser purchase/entry UX and SDK paid-mode representation.
- Reconcile Python settlement, SDK state/events and frontend event playback.
