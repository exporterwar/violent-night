# Stake Engine SDK Implementation Plan

## Objective

Build VIOLENT NIGHT as a Stake Engine-compatible 7×7 Cluster Pays game using the official Math SDK and Web SDK, with math-generated outcomes consumed by the RGS and rendered by the frontend.

## Verified source snapshots

- Math SDK: `141b4e89065ac4400769709a919259a923430c4d`
- Web SDK: `1843d60cedb94b390e641b563f32ad64353bec5e`

These are inspected upstream branch snapshots, not release tags or a compatibility certification. See `docs/SDK_SOURCE_AUDIT.md`.

## Technical boundaries

- **Math SDK:** Python-based game math, state transitions, outcome generation, simulation, lookup tables and publishing assets.
- **Web SDK:** Svelte/PixiJS frontend, presentation and animation of server-provided book events.
- **RGS:** Wallet/session integration and round lifecycle. The frontend must not calculate or decide payouts.
- **Source of truth:** Exact SDK source and official docs. Sample games are references for structure and code paths, not approved payout math.

## Stages

### Stage 0 — Specification and source verification

- [x] Inspect repository and current project docs.
- [x] Inspect official Math SDK template and 7×7 cluster sample source.
- [x] Inspect Web SDK cluster app event types, handlers and playback utilities.
- [x] Record inspected source SHAs and relevant source paths.
- [x] Record documented Windows toolchain requirements.
- [ ] Complete RGS schema verification against the current API contract and staging behavior.
- [ ] Obtain owner approval for all Priority 0 product decisions.
- [ ] Verify the exact Studio math file format and acceptance requirements for generated VIOLENT NIGHT assets.

**Current status:** Source inspection is substantially complete; product approval and end-to-end RGS/Studio verification remain open. The audit did not execute either SDK.

### Stage 1 — Math SDK foundation

- [ ] Establish `games/violent_night/` inside a checkout of pinned Math SDK (`141b4e89065ac4400769709a919259a923430c4d`).
- [ ] Port provisional rules into SDK-native state, calculations, executables, events and overrides; do not copy sample-game math.
- [ ] Add deterministic unit tests for cluster evaluation, cascades, multipliers, feature transitions and win caps.
- [ ] Generate SDK-native books and lookup tables for every paid mode; optimize weights and run official format checks.
- [ ] Preserve Studio `index.json`, LUT CSV and compressed JSONL books separately from source.

**Gate:** Implement the SDK integration scaffold and deterministic mechanics now. Do not optimize or publish a mode until its complete rules and paid cost are resolved.

**Exit criteria:** Tests pass and a small development build can be generated reproducibly.

### Stage 2 — Math design and simulation

- [ ] Design symbol distributions and paytable from approved rules.
- [ ] Run 10,000,000 standalone diagnostic Base rounds and 1,000,000 diagnostic rounds per paid-feature mode by default.
- [ ] Generate SDK-native discrete books and optimize per-mode LUT weights.
- [ ] Calculate weighted RTP, volatility, hit frequency, feature contribution, bonus frequency and max-win probability from final LUTs.
- [ ] Verify the maximum win is 50,000× on the approved mode-cost basis.
- [ ] Preserve simulation reports and configuration alongside the relevant build/version.

**Exit criteria:** Every mode has SDK-generated books, optimized weights, matching book/LUT payouts and successful official format checks; each mode's weighted RTP is within Stake Engine's acceptance band and rare-event targets are separately evidenced.

### Stage 3 — Frontend

- [ ] Implement the 7×7 presentation using the verified Web SDK architecture.
- [ ] Consume the actual Math SDK/RGS book-event contract.
- [ ] Animate wins, cascades, feature transitions and special spins without inventing outcomes client-side.
- [ ] Add rules, paytable, bet controls, accessibility/responsive behavior and required confirmations.

**Exit criteria:** Every supported event renders correctly and displayed results match server/RGS results.

### Stage 4 — RGS integration and QA

- [ ] Implement the documented authentication, play and end-round lifecycle.
- [ ] Test incomplete rounds, zero-payout completion and non-zero payout completion.
- [ ] Verify currency precision, bet modes, limits, replay and reconnect behavior.
- [ ] Run end-to-end tests across all modes and device sizes.

**Exit criteria:** RGS integration, math outputs, frontend and approval checklist are verified together.

## Engineering rules

- Never hardcode a payout in the frontend.
- Never use a sample game's RTP, paytable, symbol weights, win cap or feature price as VIOLENT NIGHT math.
- Never change a published math configuration without regenerating and revalidating dependent artifacts.
- Record SDK commit hashes, build commands and simulation results.
- Do not commit secrets, session IDs, wallet credentials or private keys.
- Keep generated/publishable artifacts only where required by the current Studio publishing workflow; do not blanket-ignore them without checking the output contract.
