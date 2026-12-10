# Validation status — 2026-12-10

| Gate | Status |
|---|---|
| Approved rules snapshot | Copied |
| Pinned Math SDK adapter | Copied; recent event changes are source-level only |
| Math ↔ Web event names | Audited against pinned cluster app |
| Math runtime tests | Not run; queued Actions runner issue remains |
| Math feature lifecycle | Not runtime-certified; source/API review incomplete |
| Reel/paytable calibration | Not started; provisional |
| LUT optimization | Not started |
| Math publish files (index/LUT/books) | Not generated |
| Web SDK retrigger patch | Drafted against pinned handler; provider bet-mode key unresolved |
| Full Web SDK app fork | Not copied/integrated |
| VIOLENT NIGHT artwork/symbol mapping | Not integrated |
| Frontend typecheck/build | Not run |
| RGS playback/staging | Not tested |
| Bonus Chaser player-stop contract | Unresolved; excluded from upload |
| Studio upload/acceptance | Not done |

## Static review notes
- Corrected the regular-bonus test's expected multipliers to match the method's intentional low-to-high settlement while preserving the caller's wins-list order. The input list is not reordered; its first entry therefore receives 2× and its second entry receives the activation-only 1× in that test.
- Replaced the custom multiplier-event helper with the pinned Math SDK's own `update_global_mult_event(gamestate)` function. The pinned source defines the `updateGlobalMult` payload and appends it through `Book.add_event`; runtime playback is still unverified.
- Corrected the Regular Bonus settlement test's payout assertion: the original input order is retained, while the smaller A connection receives 1× and the larger K connection receives 2×, yielding `[8.0, 2.0]` in the original `[K, A]` list order.
- Corrected the gated run script's ruleset path to the actual isolated-package location: `stake-upload/spec/OWNER_APPROVED_RULESET.md`.
- Removed a redundant `reset_fs_spin` override. The inherited executable hook is now the single owner of Free Spin multiplier/spin-award state initialization.
- Pinned SDK lifecycle review confirmed `reset_book()` resets the displayed global multiplier, while Free Spin retriggers do not reset it automatically. Regular retriggers now reset both progression state and the frontend-visible global multiplier with the SDK-native `updateGlobalMult` event; Super Free Spins preserve both. Added a regression assertion. This is source-level verification only.
- `run.py` remains deliberately gated; do not generate books from provisional strips/paytable.

## Next gates
1. Resolve CI queue / obtain runnable pinned SDK environment.
2. Run adapter tests and repair actual runtime errors.
3. Verify book event order and payout metadata against SDK/Web SDK.
4. Calibrate each mode and generate SDK-produced publish artifacts.
5. Fork the pinned Web SDK app, apply the retrigger patch using the confirmed RGS mode key, integrate art and RGS lifecycle.
6. Build, replay generated books, stage in RGS, and validate upload package.

Source inspection and source commits are not runtime test results. Do not mark any pending gate complete without recorded output.
