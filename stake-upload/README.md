# Stake Engine upload workspace

<badge-placeholder>

**Current state: NOT PUBLISHABLE.** The canonical Math SDK adapter at `math-sdk/games/violent_night/` passed pinned SDK runtime CI run #120, including real Base, Regular Bonus Buy and Super Free Spins round smoke tests plus adapter tests. Python math unit-test evidence is recorded as passing. These checks do not certify RTP or final book/LUT parity.

## Workspace layout

- `math-sdk/games/violent_night/` — canonical Stake Math SDK candidate.
- `spec/OWNER_APPROVED_RULESET.md` — copy of the owner-approved V1 gameplay rules.
- `web-sdk/` — pinned Web SDK event contract and targeted retrigger-handler guidance; not a complete app.
- `VALIDATION_STATUS.md` — exact CI evidence and outstanding release gates.

## Publishing contract

The Math SDK must generate `library/publish_files/index.json`, one LUT CSV per published mode, and the corresponding JSONL/Zstandard book files. Do not hand-author or fabricate generated outcomes. LUT payouts must match each book's `payoutMultiplier` exactly.

The frontend upload must be a complete production build with `index.html` at the root and relative assets. The current `client/` demo uses local randomness/demo credits and is not an RGS frontend.

## Remaining blockers

- Paytable, reel strips, symbol weights and distribution quotas remain provisional.
- Diagnostic simulation reports and per-mode calibration are not verified.
- No final `index.json`, LUTs or outcome books have been generated; `run.py` remains gated by `SDK_RULES_PARITY_VERIFIED = False`.
- Full Web SDK app build, typed event playback and reconnect handling are pending.
- The actual provider/Studio bet-mode key is not confirmed.
- Bonus Chaser's player-controlled stop contract remains unresolved and Chaser is excluded from SDK upload modes.
- No RGS staging, wallet settlement validation or Studio acceptance has been performed.

Pinned dependencies: Math SDK `141b4e89065ac4400769709a919259a923430c4d`; Web SDK `1843d60cedb94b390e641b563f32ad64353bec5e`.
