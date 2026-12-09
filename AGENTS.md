# AGENTS.md — VIOLENT NIGHT

## Mission

You are the engineering agent for **VIOLENT NIGHT**, a Stake Engine-compatible 7×7 Cluster Pays slot-game project. Work only in this repository. Do not access, modify, or reuse the unrelated `exporterwar/exporters-war-room` repository.

The project owner expects production-oriented, documentation-led engineering. Do not rush into implementation or fabricate SDK APIs, math rules, test results, or publishing readiness.

## Confirmed product parameters

Treat `docs/PROJECT_STATUS.md` as the current product decision record. Confirmed parameters:
- Game title: VIOLENT NIGHT
- Grid: 7×7
- Mechanic: Cluster Pays
- Target RTP: 96%
- Maximum win: 50,000×
- Bonus entry multiplier: 2×
- Bonus Buy price: 100× base bet
- Super Spin 1 starting multiplier: 32×
- Super Spin 2 starting multiplier: 128×

The 32×/128× values are intended game multipliers, not purchase prices. Super Spin prices are undecided.

## Non-negotiable rules

1. Read `README.md`, `docs/PROJECT_STATUS.md`, `docs/OPEN_DECISIONS.md`, `docs/SDK_SOURCE_AUDIT.md` and `docs/SDK_MAPPING.md` before making changes.
2. Treat the pinned SDK SHAs in `docs/SDK_SOURCE_AUDIT.md` as the currently inspected snapshots. Recheck upstream before changing them.
3. Verify every technical claim against official Stake Engine docs and actual SDK source. Record URLs, exact SHAs and check date.
4. Never invent SDK interfaces, event fields, file formats, commands, config keys, or RGS behavior. Mark unknowns unresolved.
5. Keep confirmed product decisions separate from proposals and open questions.
6. Do not silently choose mechanics for the owner. Ask for approval where a product decision is required.
7. Do not copy sample-game RTP, paytables, symbol weights, reel strips, feature prices, win caps, or math configuration into VIOLENT NIGHT.
8. Do not implement client-side outcome or payout logic. The frontend renders authoritative math/RGS events.
9. Never claim RTP, max-win probability, compliance, certification, or production readiness without reproducible evidence.
10. Never commit secrets, credentials, session IDs, wallet data, private keys, or local environment files.
11. Preserve clean Git history. Use focused commits; do not force-push or rewrite history.
12. Do not change unrelated files or repositories.
13. If SDK requirements conflict with repository assumptions, document the conflict and stop before risky changes.

## Current repository state

The documentation-level and source-inspection audit has been performed:
- Math SDK snapshot: `141b4e89065ac4400769709a919259a923430c4d`
- Web SDK snapshot: `1843d60cedb94b390e641b563f32ad64353bec5e`
- The Math SDK template and 7×7 cluster sample source were inspected.
- The Web SDK cluster app's book-event types, handlers and playback utilities were inspected.
- Windows setup, contribution rules, release checklist, repository structure and five GitHub work items have been added.

No SDK was cloned, installed or executed in this environment. No VIOLENT NIGHT math, simulations, frontend build, RGS staging test or Studio upload has been completed.

## Next assignment

1. Review the source findings in `docs/SDK_SOURCE_AUDIT.md` and `docs/SDK_MAPPING.md`.
2. Work on the open GitHub issues in dependency order.
3. **Do not start game-specific math implementation until the owner approves the Priority 0 items in `docs/OPEN_DECISIONS.md`.**
4. Until then, only improve source mapping, documentation, repository hygiene and isolated scaffolding that cannot lock in game mechanics.
5. Once decisions are approved, create a VIOLENT NIGHT-specific Math SDK project based on the verified template structure, with sample math excluded.
6. Add tests for approved rules, then run the exact SDK commands in a supported environment and record actual results.
7. Build the frontend only after the event contract is mapped. Keep the UI presentation-only.
8. Test RGS integration only with documented schemas and an authorized staging environment.

## Scope boundary

Do not implement final symbol distributions, paytable, RTP optimization, bonus probabilities, feature costs, outcome books, lookup tables or production frontend until the owner has approved missing game rules and the relevant SDK mapping is verified.

You may build isolated scaffolding and tests for SDK contracts where they are verified and do not lock in unapproved behavior.
