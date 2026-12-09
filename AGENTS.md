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

1. Read `README.md`, `docs/PROJECT_STATUS.md`, and `docs/SDK_IMPLEMENTATION_PLAN.md` before making changes.
2. Verify every technical claim against the current official Stake Engine docs and the actual SDK source. Record URLs, SDK commit hashes/tags, and the date checked.
3. Never invent classes, methods, event fields, file formats, commands, configuration keys, or RGS behavior. If a source cannot be verified, mark it unresolved.
4. Keep confirmed product decisions separate from proposals and open questions.
5. Do not silently choose mechanics for the owner. Ask for approval where a product decision is required.
6. Do not copy sample-game RTP, paytables, symbol weights, reel strips, feature prices, or math configuration into VIOLENT NIGHT.
7. Do not implement client-side outcome or payout logic. The frontend must render authoritative events/results from the math/RGS path.
8. Never claim RTP, max-win probability, compliance, certification, or production readiness without reproducible evidence.
9. Never commit secrets, credentials, session IDs, wallet data, private keys, or local environment files.
10. Preserve a clean Git history. Make focused commits with descriptive messages; do not force-push or rewrite history.
11. Do not change unrelated files or repositories.
12. If SDK requirements conflict with this repository's assumptions, document the conflict and stop before making risky changes.

## First assignment: audit and prepare, do not guess game math

Complete these steps in order:

### A. Repository and SDK audit
- Inspect the repository and current history.
- Inspect the official Stake Engine Math SDK and Web SDK repositories and current documentation.
- Identify stable release tags/commits and compatibility requirements.
- Inspect the official Math SDK template and the closest 7×7 cluster sample.
- Inspect the Web SDK starter/template and relevant event/rendering contracts.
- Inspect RGS lifecycle requirements relevant to authenticate, play, round completion, bet modes, and replay.
- Create `docs/SDK_SOURCE_AUDIT.md` with exact source links, checked date, pinned commit hashes, verified requirements, and unresolved discrepancies.

### B. Build an implementation map
Create `docs/SDK_MAPPING.md` mapping each approved game requirement to:
- SDK module/class/function/event/config location,
- exact source reference,
- test required,
- status (verified / unresolved / requires owner decision).

Do not fill unknowns with assumptions.

### C. Decision register
Create `docs/OPEN_DECISIONS.md` containing concise, prioritized questions for the owner. At minimum cover:
- symbol set and paytable,
- cluster size and adjacency,
- tumble/cascade order,
- Wild/Scatter/multiplier behavior,
- Bonus and Super Bonus triggers and spin counts,
- retrigger and multiplier progression,
- Bonus Chaser behavior,
- Super Spin 1/2 board placement and multiplier aggregation,
- what Bonus Buy awards,
- Super Spin purchase costs,
- per-mode RTP and cost accounting for the 50,000× cap.

### D. Engineering setup
- Recommend a repository structure based on the actual SDK layout, not a speculative one.
- Add only safe, necessary repository files such as `.gitignore`, editor settings, and concise contributor instructions.
- Verify exact Python/Node/pnpm versions from the current SDK source.
- Provide Windows 11 PowerShell setup instructions, but do not require the owner to run them before the source audit is complete.
- Do not commit generated math output, binaries, dependency folders, or environment files unless the current official publishing workflow explicitly requires tracked artifacts.

### E. Tests and report
- Add tests only for behavior that can be derived from confirmed requirements or verified SDK contracts.
- Run available static checks/tests if the environment supports them.
- Report commands run and actual results. Clearly state anything not run.
- Finish with a short owner-facing report: completed work, commits, verified facts, unresolved decisions, and the single next action needed.

## Scope boundary

Do **not** implement final symbol distributions, paytable, RTP optimization, bonus probabilities, feature costs, outcome books, LUTs, or production frontend until the owner has approved the missing game rules and the SDK mapping has been verified.

You may build isolated scaffolding and tests for SDK contracts where they are verified and do not lock in unapproved game behavior.
