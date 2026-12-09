# Engineering Handoff — VIOLENT NIGHT

## Objective

Continue the engineering preparation for VIOLENT NIGHT in this repository. The initial documentation and source inspection pass is complete. Work from the current repository state; do not repeat completed work without checking it.

## Read first

1. `AGENTS.md`
2. `README.md`
3. `docs/PROJECT_STATUS.md`
4. `docs/OPEN_DECISIONS.md`
5. `docs/SDK_SOURCE_AUDIT.md`
6. `docs/SDK_MAPPING.md`
7. `docs/SDK_IMPLEMENTATION_PLAN.md`

## Audited upstream snapshots

- Math SDK: `141b4e89065ac4400769709a919259a923430c4d`
- Web SDK: `1843d60cedb94b390e641b563f32ad64353bec5e`

The source audit includes the official Math SDK template and cluster sample, cluster calculation and state flow, plus the Web SDK cluster app's typed book events, event handlers and playback/resume utilities.

## Current state

- Product parameters are recorded.
- Product mechanics remain incomplete; see `docs/OPEN_DECISIONS.md`.
- Source audit and implementation map exist.
- Windows 11 setup and repository contribution/release guidance exist.
- GitHub issues #1–#5 track owner decisions, math foundation, frontend mapping, RGS integration and validation.
- No game math, simulations, production frontend, RGS integration or Studio upload has been implemented/run.

## Work instructions

1. Verify the current repository state and open issues before making changes.
2. Improve exact source mapping where a source reference or test is still missing.
3. Do not implement product mechanics until the owner explicitly approves them.
4. Do not copy sample cluster paytable, reels, RTP, win cap, scatter thresholds, feature cost or payout distributions.
5. Do not claim local checks, builds, simulations, RGS tests or Studio validation unless actually executed.
6. Use focused commits and update docs when facts or approved decisions change.
7. If a required task needs local Windows execution or an authorized RGS/Studio account, prepare exact commands and instructions, then clearly report the external dependency.

## Immediate blocker

The single product blocker is owner approval of the Priority 0 decisions in `docs/OPEN_DECISIONS.md`. Until those decisions are approved, work on documentation, source verification and safe project scaffolding only.
