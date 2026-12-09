# Repository Structure

This tree reflects the current repository on `feat/approved-rules-reconciliation`. The owner-approved gameplay specification is `OWNER_APPROVED_RULESET.md`.

```text
.
├── AGENTS.md
├── CODEX_HANDOFF.md
├── README.md
├── client/                         # visual-only demo; local randomness, not RGS-connected
├── docs/                           # rules, status, SDK mapping, release gates
├── math/                           # Python diagnostic math engine and tests
│   ├── docs/
│   ├── src/violent_night/
│   └── tests/
└── sdk/violent_night/               # Stake Engine adapter scaffold
    ├── game_config.py
    ├── game_calculations.py
    ├── game_events.py
    ├── game_executables.py
    ├── game_optimization.py
    ├── game_override.py
    ├── gamestate.py
    ├── readme.txt
    ├── run.py
    ├── reels/
    └── tests/
```

## Stake Engine project structure

The pinned Math SDK template separates configuration, calculations, events, executables, optimization setup, override logic, game state and run orchestration under `games/<game_id>/`. The SDK creates the `library/` folders and generated outputs. Do not fabricate generated books, LUTs or config assets by hand. Official structure reference: https://stake-engine.com/docs/math/high-level-structure/game-structure.

## Current caveats

- SDK adapter files now include the template-named `game_optimization.py` and `readme.txt`, but optimization is deliberately blocked until per-mode targets are calibrated.
- The current reel CSVs still contain legacy `C` tokens and must be rebuilt from a verified symbol distribution; do not arbitrarily remap them.
- The client remains a static visual demo with `Math.random()` and is not a production frontend.
- The SDK adapter is not yet at gameplay parity; see `SDK_MAPPING.md` and `STAKE_ENGINE_OUTCOME_PIPELINE.md`.
