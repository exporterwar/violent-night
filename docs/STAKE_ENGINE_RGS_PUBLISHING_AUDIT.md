# VIOLENT NIGHT — Stake Engine RGS & Publishing Audit

Audit date: 2026-12-11
Repository: exporterwar/violent-night
Branch: feat/violent-night-clean-stake-package

This document separates official Stake Engine requirements from the current repository evidence. It is an implementation checklist, not a claim of RGS, Studio, or publishing readiness.

## 1. Official architecture

Engine games are static front-end files plus precomputed math outcomes. The RGS selects a weighted outcome from the published math files, returns its recorded events to the front end, and settles the wallet. The browser must render the RGS outcome; it must not independently decide or alter payouts.

Official sources:
- RGS: https://stake-engine.com/docs/rgs
- Wallet endpoints: https://stake-engine.com/docs/rgs/wallet
- Math file format: https://stake-engine.com/docs/math/math-file-format
- Web SDK: https://stake-engine.com/docs/front-end
- Front-end getting started: https://stake-engine.com/docs/front-end/getting-started

## 2. Required RGS session and wager lifecycle

1. Parse the launch query parameters: sessionID, rgs_url, lang, currency, device, social and demo. Never hardcode rgs_url; it can change.
2. Call POST /wallet/authenticate before any other authenticated RGS endpoint.
3. Read the returned balance, currency, minBet, maxBet, stepBet, betLevels, gameModes, jurisdiction flags and any unfinished round.
4. Validate every selected base bet against minBet/maxBet and stepBet. Use returned gameModes and mode cost multipliers; do not invent local mode costs.
5. Call POST /wallet/play with the base bet as an integer in six-decimal API units, sessionID and exact configured mode name. Debit is base bet multiplied by that mode's cost multiplier.
6. Render the returned round state/events. Do not generate a replacement outcome in the browser.
7. If round.active is false, the zero-payout round is already closed. If true, finish the recorded animation and call POST /wallet/end-round to settle it.
8. A player can have only one active round. Do not allow a second play while one remains active.
9. For multi-step rounds/bonus animations, use POST /bet/event to record the last watched event. On reload, authenticate and resume the unfinished round from the returned round/event state.
10. Handle RGS errors, disconnects, duplicate clicks, pending round state, balance refresh and currency formatting safely.

RGS money uses integer values with six decimal places (1.00 = 1,000,000). Currency is display-only for game logic. Support unknown currency codes gracefully. Bet wins may require more display decimals than the balance.

## 3. Bet Replay — mandatory

Official source: https://stake-engine.com/docs/approval-guidelines/game-replay-requirements

Every new game must support Bet Replay. Replay is public and does not require a player session.

Required behavior:
- Detect replay=true.
- Read game, version, mode, event, rgs_url and optional currency/amount/lang/device/social/demo query parameters.
- Fetch GET /bet/replay/{game}/{version}/{mode}/{event}.
- Render the returned recorded state exactly; never regenerate the round.
- Show loading, error and replay-ready states; provide Play, Play Again and full-round animation.
- Disable all betting, balance/session calls and normal-play transitions in replay mode.
- Show bet cost, mode cost multiplier, real cost, currency and final win.
- Support Popout S and social wording.
- Be able to provide event IDs for normal win, big win, max win, loss, and bonus trigger in each applicable mode.

## 4. Social Mode and jurisdiction

Official sources:
- https://stake-engine.com/docs/approval-guidelines/jurisdiction-requirements
- https://stake-engine.com/docs/faq

Social Mode is required before release. Detect it from the launch URL social=true parameter, not by inferring it from authenticate jurisdiction flags.

When social=true, scan every player-facing string, including:
- Main controls, wager labels and bet selectors
- Bonus Buy buttons and confirmations
- Paytable and help/rules
- Loading, error and confirmation messages
- Settings, autoplay menus and replay UI
- Mobile and popout layouts

Use approved social/sweeps replacement wording throughout. Leave language selection to the platform; do not add an in-game language switcher. Test using Studio's Social Mode toggle.

## 5. Bet sizing and payout display

Official RGS source: https://stake-engine.com/docs/rgs

- Bet must be within authenticate minBet/maxBet and divisible by stepBet.
- Prefer the returned betLevels.
- New submissions should support small USD denominations such as $0.01, $0.02, $0.05 and $0.10.
- If minimum win is >= 0.1x, display three decimal places where needed for small bets. If minimum win is < 0.1x, four decimal places are required.
- Balance display need not exceed two decimals; in-game wins must show exact amounts.
- API amounts are integer six-decimal units.

OWNER DECISION RESOLVED — the owner explicitly approved a $0.10 USD minimum base bet on 2026-12-11. This aligns with the documented small-denomination expectation at the $0.10 level. The final Studio/operator bet-level template, minBet, maxBet and stepBet still require verification; do not assume the live configuration from this owner decision alone.

## 6. Math publication package

Official source: https://stake-engine.com/docs/math/math-file-format

A one-mode package needs:
- index.json
- Headerless CSV lookup table with three uint64 integer columns: simulation ID, weight, payout multiplier
- Game logic as JSON Lines, normally Zstandard-compressed .jsonl.zst

For multiple modes, index.json lists each mode's unique name, cost, events file and weights file. Current VIOLENT NIGHT target modes are Base (1x), Regular Bonus Buy (50x), Super Free Spins (100x). Names and mode keys must match the published config and RGS behavior exactly.

Publication constraints include:
- At least one mode and no more than 20 modes.
- Mode name required, max 32 characters, only letters, digits, hyphen and underscore; unique case-insensitively.
- Cost >= 1.
- Every referenced events and weights file must exist.
- CSV values are base-10 uint64 integers, no header, no decimals/spaces.
- Row order aligns exactly between LUT and game-logic JSONL.
- Weight sum must be positive and fit uint64; zero-weight rows are never selected.
- At least one non-zero-weight outcome must pay.
- CSV payout must exactly match the corresponding book payoutMultiplier.
- Book rows require id, events and nonnegative integer payoutMultiplier.
- Each JSON round <= 1 MiB; each game-logic file < 4 GiB.
- RTP is weighted expected payout divided by mode cost.

The SDK is optional, but any custom generator must produce files that exactly satisfy the published format and pass Studio validation.

## 7. Precision compatibility blocker

The official math file format describes payout multipliers as integer hundredths (e.g. 25 = 0.25x, 75 = 0.75x). The pinned Math SDK verifier currently enforces a stricter multiple-of-10 payout rule. The current Python LUT audit reader was changed to accept exact integer hundredths, but this does not alter the vendor SDK verifier and does not prove Studio acceptance.

Required resolution:
1. Preserve all owner-approved paytable values exactly.
2. Do not patch or bypass the vendor SDK verifier.
3. Obtain explicit Stake Support confirmation or run a controlled, non-production Studio acceptance test after authorization.
4. Until then, fractional-hundredths publishing compatibility remains unverified.

## 8. Studio submission and publishing checklist

Official sources:
- https://stake-engine.com/docs/approval-guidelines/submission-checklist
- https://stake-engine.com/docs/approval-guidelines
- https://stake-engine.com/docs/approval-guidelines/general-disclaimer
- https://stake-engine.com/docs/approval-guidelines/front-end-communication
- https://stake-engine.com/docs/approval-guidelines/game-quality-rankings
- https://stake-engine.com/docs/operators/stake

Before submission, Studio checks:
- 3:4 game tile set as cover.
- 16:9 cover art in media library.
- A front-end version and a math version are both published.
- Math passes every critical test.
- At least one bet-level template fits the game.
- Open review limit: one at a time before first game goes live; five after that.
- General disclaimer included in game rules.
- Social Mode has no restricted phrases.
- Distribution choices completed.

Required disclaimer must clearly communicate:
- Malfunction voids all wins and plays.
- Consistent internet connection is required.
- Reload after disconnection to finish unfinished rounds.
- Expected return is calculated over many plays.
- Display is illustrative and not representative of a physical device.
- Winnings are settled according to the RGS response, not browser events.

General publishing restrictions:
- Games must be stateless: each bet independent of previous outcomes.
- No jackpots, gamble features, continuation or early cashout.
- Original IP/assets only; no Stake branding/themes; no prohibited or underage-appealing content.
- Final front end must be a complete production build with index.html at root and relative asset paths.
- Front end and math are published separately as immutable versions.
- Reviewer assesses functionality, clarity, communication and technical performance.
- Three reviewers score up to 9 points; 6+ passes. Below 6 locks the approval thread for 3 days before resubmission.
- Once approved, underlying math, modes and gameplay mechanics generally cannot be changed except when Engine requests it. Freeze the game before requesting approval.

Front-end quality checks include unique art/audio, no broken assets, mobile usability, small Popout S/L support, no scrolling in game frame, responsive scaling, clean animation and performance.

Stake operator release occurs only after Studio approval and Stake's own import/setup/release process. Studio approval is not a guarantee of lobby placement or a specific release time.

## 9. Repository evidence — current state

Verified from the working branch:
- client/src/App.svelte is a local visual demo: local credits, Math.random board, timeout-based spin and no RGS calls. It is explicitly labelled demo/development.
- client/package.json contains Vite/Svelte scripts but no Engine TypeScript client dependency.
- No verified full Web SDK RGS integration or replay implementation is present in the inspected client.
- No production math books, LUTs or index.json have been generated or accepted.
- stake-upload/math-sdk/games/violent_night/game_config.py remains provisional and incompatible with approved V1: provisional paytable and legacy reel symbols remain.
- run.py keeps SDK_RULES_PARITY_VERIFIED=False and blocks book generation.
- RGS staging wallet, interrupted-round recovery and reconnect are not validated.
- Studio upload/acceptance is not done.
- Exact owner-approved paytable is wired into Python rules, but downstream payout handling still uses floats and needs an integer-exact audit/refactor.
- Reel counts/order/seed are not owner-approved; no calibration run is authorized.
- Target 96.5% RTP is not certified.

## 10. Ordered remaining work / release gates

1. Verify that the Studio/operator bet-level template and live RGS minBet/maxBet/stepBet support the owner-approved $0.10 USD minimum.
2. Finish integer-exact payout, multiplier, cumulative-cap and serialization pipeline with regression tests.
3. Obtain Stake precision compatibility answer for fractional hundredths.
4. Complete V1 Python-to-pinned-SDK parity without modifying vendor SDK.
5. Resolve approved BR0/FR0 symbol counts, strip order and seed; migrate away from legacy WILD strips.
6. Build a real Web SDK-compatible front end with RGS wallet flow and event playback.
7. Implement mandatory Bet Replay and public replay endpoint integration.
8. Implement Social Mode wording and test all player-facing surfaces.
9. Add complete game rules, required disclaimer, paytable, win precision, error/reconnect behavior and currency formatting.
10. Build and test production front-end assets on desktop, mobile and Popout S/L.
11. Generate 10M diagnostic rounds per mode only after parity/calibration approval; then generate and verify weighted LUT/books/index.
12. Pass all SDK/Studio critical math tests, risk checks, bet-level template and exact book/LUT parity.
13. Test authorized RGS staging: base play, zero win, win settlement, each bonus mode, active-round guard, disconnect/reconnect, /bet/event recovery, replay, max win and currency/bet constraints.
14. Prepare tile/cover art, distribution selection, rules/disclaimer, and all review artifacts.
15. Publish front and math versions separately; run Studio submission checklist; submit only after all gates pass.

No RGS integration, replay compliance, Studio acceptance, RTP certification or publishing readiness is claimed by this audit.
