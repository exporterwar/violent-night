# Repository Structure

This document describes the current intended structure. It deliberately avoids creating a speculative app or math package before the pinned SDK layout and game decisions are approved.

```text
.
├── AGENTS.md
├── CODEX_HANDOFF.md
├── CONTRIBUTING.md
├── README.md
├── .gitignore
└── docs/
    ├── OPEN_DECISIONS.md
    ├── PROJECT_STATUS.md
    ├── PROJECT_STRUCTURE.md
    ├── RELEASE_CHECKLIST.md
    ├── SDK_IMPLEMENTATION_PLAN.md
    ├── SDK_MAPPING.md
    ├── SDK_SOURCE_AUDIT.md
    └── WINDOWS_SETUP.md
```

## Future implementation boundary

The official Math SDK separates reusable engine code under `src/` from game-specific code under `games/<game_id>/`. Its current cluster sample uses separate configuration, calculation, event, executable, override, state and run files. Do not copy the sample math.

The official Web SDK is a monorepo with per-game apps under `apps/` and shared packages under `packages/`. Its cluster app is the closest rendering/event reference for this project. A VIOLENT NIGHT app folder and module name should be selected only after event mapping and product mechanics are approved.

Generated Math SDK publishing assets must be tracked or ignored only according to the current Studio contract. This repository does not blanket-ignore publish files.
