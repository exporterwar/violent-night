# Stake Engine SDK Implementation Plan

## Objective

Build VIOLENT NIGHT as a Stake Engine-compatible game using the official Math SDK and Web SDK, with math-generated outcomes consumed by the RGS and rendered by the frontend.

## Technical boundaries

- **Math SDK:** Python-based game math, state transitions, outcome generation, simulation, lookup tables and publishing assets.
- **Web SDK:** Svelte/PixiJS frontend, presentation and animation of server-provided game events.
- **RGS:** Wallet/session integration and round lifecycle. The frontend must not calculate or decide payouts.
- **Source of truth:** The exact SDK version and its current source/docs. Sample games are references for structure and mechanics, not approved payout math.

## Stages

### Stage 0 — Specification and source verification

- Confirm every game mechanic and bet mode.
- Pin the SDK revisions used for development.
- Inspect the Math SDK template and the 7×7 cluster sample.
- Verify actual data formats, event schemas, multiplier calculation semantics, output naming and simulation acceptance requirements.
- Resolve documentation ambiguities before relying on them.

**Exit criteria:** Approved game rules and a verified technical mapping from each rule to SDK classes, calculations, events and output artifacts.

### Stage 1 — Math SDK foundation

- Establish a clean project from the official template.
- Implement state, calculations, executables, events and overrides according to the pinned SDK.
- Add deterministic unit tests for cluster evaluation, cascades, multipliers, feature transitions and win caps.
- Keep generated outputs separate from source code and document exactly which outputs are required for publishing.

**Exit criteria:** Tests pass and a small development build can be generated reproducibly.

### Stage 2 — Math design and simulation

- Design symbol distributions and paytable from the approved rules.
- Simulate every paid mode independently.
- Measure RTP, volatility, hit frequency, base-game/feature contribution, bonus frequency, max-win probability and cap behavior.
- Verify the maximum win is 50,000× on the correct mode-cost basis.
- Preserve simulation reports and configuration alongside the relevant build/version.

**Exit criteria:** All mode-specific math meets the documented Stake Engine requirements and the project's approved targets.

### Stage 3 — Frontend

- Implement the 7×7 presentation in the Web SDK.
- Consume the actual Math SDK/RGS event contract.
- Animate wins, cascades, feature transitions and special spins without inventing game outcomes client-side.
- Add rules, paytable, bet controls, accessibility/responsive behavior and required confirmations.

**Exit criteria:** Every supported event renders correctly and displayed results match server/RGS results.

### Stage 4 — RGS integration and QA

- Implement the documented authentication, play and end-round lifecycle.
- Test incomplete rounds, zero-payout completion and non-zero payout completion.
- Verify currency minor-unit handling, bet modes, limits, replay and reconnect behavior.
- Run end-to-end tests across all modes and device sizes.

**Exit criteria:** RGS integration, math outputs, frontend and approval checklist are verified together.

## Integration notes to verify against the pinned SDK

The documented wallet lifecycle includes authentication before play, a play request with amount/session/mode, and end-round handling after round activity is complete. Non-zero payout rounds require explicit end-round completion; zero-payout rounds may auto-complete. Treat the current RGS API schema as authoritative when implementing.

## Engineering rules

- Never hardcode a payout in the frontend.
- Never use a sample game's RTP, paytable, symbol weights or feature price as VIOLENT NIGHT math.
- Never change a published math configuration without regenerating and revalidating its dependent artifacts.
- Record SDK commit hashes, build commands and simulation results.
- Do not commit secrets, session IDs, wallet credentials or private keys.
- Keep generated/publishable artifacts only where required by the current Stake Engine publishing workflow; do not blanket-ignore them without checking the SDK output contract.
