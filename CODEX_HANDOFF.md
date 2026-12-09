# Engineering Handoff — VIOLENT NIGHT

## Authority

- Owner-approved gameplay rules: `docs/OWNER_APPROVED_RULESET.md`.
- Project state and blockers: `docs/PROJECT_STATUS.md`.
- Pinned Math SDK: `141b4e89065ac4400769709a919259a923430c4d`.
- Pinned Web SDK: `1843d60cedb94b390e641b563f32ad64353bec5e`.

Gameplay decisions are locked. Do not ask the owner to repeat them. Do not reopen them as product questions. Record technical incompatibilities instead.

## Current branch and work

Branch: `feat/approved-rules-reconciliation`.

Python rules, symbol inventory, unique Scatter accounting, cascade loop, Wild assignment, Free Spins state, connection progression and Chaser diagnostic state have been updated. Core tests have been rewritten; CI execution is pending. Documentation has been reconciled. The SDK adapter has updated mode declarations and template file structure, but does not yet have full gameplay parity.

## Critical blockers

1. SDK cascade-wide unique Scatter accounting and post-cascade Natural Bonus trigger timing.
2. SDK per-winning-cluster multiplier progression; current cascade-level hook is explicitly provisional.
3. Existing BR0/FR0 reel strips still contain legacy `C` symbols and must be rebuilt from an approved distribution; do not arbitrarily remap them.
4. Player-controlled Chaser disable is not yet shown to be representable by the pinned static precomputed-book/RGS model.
5. Custom event contract must be mapped to the pinned Web SDK.
6. Per-mode books/LUTs, optimization, format checks, RGS staging and Studio upload remain incomplete.

## Rules for continued work

- Work only in `exporterwar/violent-night`.
- Follow `docs/OWNER_APPROVED_RULESET.md` and official Stake Engine docs.
- Do not copy sample-game paytable, reels, weights, RTP, quotas or mechanics.
- Do not invent SDK APIs or claim unrun tests.
- Run tests in CI and record exact workflow results. If a pinned SDK interface cannot be verified, stop and document it.
