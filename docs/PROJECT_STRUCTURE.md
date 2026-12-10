# Repository Structure

This tree reflects the current working branch `feat/violent-night-clean-stake-package`. The owner-approved gameplay specification is `docs/OWNER_APPROVED_RULESET.md`.

```text
.
├── AGENTS.md
├── CODEX_HANDOFF.md
├── README.md
├── client/                              # visual-only demo; local randomness, not RGS-connected
├── docs/                                # approved rules, status, SDK mapping, release gates
├── math/                                # Python diagnostic math engine and tests
│   ├── docs/
│   ├── src/violent_night/
│   └── tests/
├── sdk/violent_night/                   # earlier adapter mirror; not canonical upload source
└── stake-upload/
    ├── VALIDATION_STATUS.md             # CI evidence and outstanding release gates
    ├── spec/OWNER_APPROVED_RULESET.md   # upload workspace copy of approved rules
    ├── math-sdk/games/violent_night/    # canonical Stake Math SDK candidate
    │   ├── game_config.py
    │   ├── game_calculations.py
    │   ├── game_executables.py
    │   ├── game_override.py
    │   ├── gamestate.py
    │   ├── game_optimization.py
    │   ├── run.py
    │   ├── reels/
    │   └── tests/
    └── web-sdk/                         # event contract, integration notes and patch; not full app
```

## Stake Engine project structure

The pinned Math SDK template separates configuration, calculations, events, executables, optimization setup, override logic, game state and run orchestration under `games/<game_id>/`. The SDK creates the `library/` folders and generated outputs. Do not fabricate generated books, LUTs or config assets by hand. Official structure reference: https://stake-engine.com/docs/math/high-level-structure/game-structure.

## Current caveats

- The canonical upload candidate is `stake-upload/math-sdk/games/violent_night/`; its pinned SDK runtime smoke test and adapter tests passed in Actions #120.
- `sdk/violent_night/` is an earlier mirror retained for reference. Do not treat it as a second independent source of truth.
- BR0/FR0 reels use the approved eight internal symbol codes (six paying symbols, WILD and SCATTER); distributions remain provisional and require calibration.
- Paytable, symbol weights and SDK distribution quotas are not calibrated. The 96.5% RTP remains a target only.
- The client remains a visual demo with local randomness and is not a production frontend.
- The Web SDK folder contains an event contract and targeted handler guidance, not a complete built app.
- SDK book generation remains blocked by the explicit `SDK_RULES_PARITY_VERIFIED = False` gate.
