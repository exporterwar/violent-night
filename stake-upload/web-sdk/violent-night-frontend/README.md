# VIOLENT NIGHT — Frontend shell

Responsive 7×7 horror-themed frontend for the approved V1 symbol inventory.

## Run
Open `index.html` in a modern browser. No build step is required.

## Included
- Responsive 7×7 board and premium black / bloody-red presentation.
- A, K, Q, J, MASK, RAVEN, SKULL and SCATTER only.
- Gold/black SKULL, icy-blue RAVEN, crimson MASK and cyan SCATTER styling.
- Bet display controls and bonus-mode presentation.

## Deliberate integration boundary
This is the visual frontend shell, not a complete pinned Stake Web SDK fork or Stake Studio upload build. The spin/wager control stays disabled until official Stake Web SDK authentication, provider configuration, RGS requests and book-event playback are connected. It generates no random outcomes and calculates no payouts.

The math package, paytable, strips, RTP inputs, books and LUTs were not modified.
