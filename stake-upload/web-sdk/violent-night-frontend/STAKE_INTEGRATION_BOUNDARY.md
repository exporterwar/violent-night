# Stake Web SDK integration boundary

Pinned upstream target: `engineio/web-sdk@1843d60cedb94b390e641b563f32ad64353bec5e`, sample app `apps/cluster`.

This frontend shell is presentation-only. Port its presentation into the pinned cluster app while preserving the official SDK lifecycle and RGS contract.

- Preserve official authentication and RGS request flow; do not hardcode an RGS URL.
- Drive the board from `reveal` and `tumbleBoard` book events.
- Drive cluster wins from `winInfo`; totals from `updateTumbleWin` / `setTotalWin`.
- Drive multiplier display from `updateGlobalMult`.
- Initial `freeSpinTrigger`: set the approved starting multiplier (1× Natural/Regular; 2× Super Free Spins).
- `freeSpinRetrigger`: add spins and preserve multiplier/connection progression for every bonus mode.
- Keep the V1 7×7 board and eight approved symbols. Do not add WILD or Bonus Chaser.
- Do not modify the Math SDK, paytable, strips, RTP inputs, books or LUTs.

Do not enable wagers until RGS session and generated-book playback are implemented and tested.
