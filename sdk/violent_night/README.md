# VIOLENT NIGHT — Earlier SDK adapter mirror

This directory is an earlier adapter mirror retained for reference. It is **not** the canonical Stake upload source. The canonical candidate is:

`stake-upload/math-sdk/games/violent_night/`

Make current SDK changes in the canonical `stake-upload/math-sdk/games/violent_night/` workspace and keep this mirror out of the publishing workflow. Do not copy this directory into a Math SDK checkout as an alternative source of truth.

## Current approved modes

- `base`: 1× base bet; Natural Bonus triggers at 4+ unique Scatters across the full Base spin/cascade sequence and awards 10 Free Spins.
- `bonus_buy`: 50× base bet; direct 10 Free Spins; first winning connection pays 1×, then progression doubles.
- `super_free_spins`: 100× base bet; direct 10 Free Spins; first winning connection pays 2×.
- `bonus_chaser`: 4× base bet; first connection activation-only, second pays 2×; player-controlled stop and 10,000× feature payout cap. It is not an SDK paid mode until the pinned RGS/static-book stop contract is verified.

## Limitations

- This mirror is not the tested canonical package. Use `stake-upload/VALIDATION_STATUS.md` for authoritative CI evidence.
- Paytable, reel strips, symbol weights and quotas remain provisional.
- No final books/LUTs or upload-ready `index.json` exist.
- Legacy Super Spin 1/2 diagnostic helpers are separate from the approved Super Free Spins mode.
