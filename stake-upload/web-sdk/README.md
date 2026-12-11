# Web SDK integration status — VIOLENT NIGHT

## Frontend added
`violent-night-frontend/` contains the VIOLENT NIGHT responsive 7×7 frontend shell, README and Stake integration boundary. It follows the approved V1 visual symbol inventory and black / bloody-red design language. It does not generate outcomes or calculate payouts; the wager control remains disabled until official RGS integration is connected.

## Official Web SDK integration status
Pinned upstream target: `engineio/web-sdk@1843d60cedb94b390e641b563f32ad64353bec5e`, app `apps/cluster`.

The frontend shell is **not** a complete fork of the pinned SDK, production build, or Stake Studio upload package. Official SDK authentication, RGS requests, provider configuration, book-event playback, custom symbol artwork and production build still need to be integrated and verified.

## Owner-approved retrigger behavior
Natural Bonus, Regular Bonus Buy, and Super Free Spins all preserve multiplier progression and connection count across retriggers. The initial Free Spin trigger sets the starting multiplier (1× for Natural/Regular; 2× for Super Free Spins). A retrigger must not reset it.

## Remaining integration work
- Port the frontend presentation into pinned `apps/cluster` while preserving SDK lifecycle and RGS authentication.
- Bind board, wins, cascades, counters and multiplier display to official book events.
- Replace sample assets/sounds with approved VIOLENT NIGHT artwork/audio.
- Confirm provider/RGS bet-mode keys and game configuration.
- Run pinned SDK typecheck, tests and production build; replay generated books in RGS/staging.

Do not treat the frontend shell as a production-ready or upload-ready Stake build.

## Math boundary
No Math SDK files, paytable, reel strips, RTP inputs, books, LUTs or math configuration were changed in this frontend pass.
