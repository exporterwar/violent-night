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

- Completed a deeper source/API audit against pinned Math SDK `141b4e89065ac4400769709a919259a923430c4d`: the custom adapter follows the SDK's `run_spin` / `run_freespin` lifecycle ordering; the SDK increments and emits each Free Spin before reveal, resets per-spin win state, and emits feature-end after the loop. The VIOLENT NIGHT override adds the cascade-wide Scatter observation window and performs retrigger checks only after the full tumble chain. This is a static comparison, not an executed simulation.
- Audited pinned `Cluster.evaluate_clusters`, `Cluster.record_cluster_wins`, `win_info_event`, `update_global_mult_event`, and `WinManager.update_spinwin`: winning positions are marked for simultaneous tumble removal; payout is added to both spin and round totals only after our cap-clipping pass; win metadata is cloned before SDK event padding. The frontend amount normalization remains necessary because the pinned SDK event serializes `winWithoutMult` and `globalMult`, but does not multiply `clusterMult` in that event payload.
- Confirmed the SDK's standard `check_freespin_entry` / `update_freespin_amount` assumes a single-board Scatter count. VIOLENT NIGHT intentionally overrides both to use unique Scatter identities accumulated across initial reveal and cascades; forced-Bonus distributions still provide the SDK's `scatter_triggers` conditions. Runtime behavior of the forced-board path remains untested.
- No code defect was confirmed by this additional static pass. In particular, no speculative changes were made to payout, Scatter tracking, or event order without executable test evidence.
- Rechecked the pinned SDK `draw_board`, `_force_special_board`, `run_freespin_from_base`, `update_freespin`, and `evaluate_wincap` implementations. Forced boards select at most one stop per eligible reel; all configured forced counts are now within that bound. The SDK emits each Free Spin before reveal and evaluates the wincap after the win has been added to the round total. The custom Free Spin loop preserves this ordering and checks retriggers after the complete cascade chain. Scatters are excluded from the paying-symbol paytable and therefore survive the SDK tumble removal pass; the cascade-wide unique-Scatter count and the live-board Scatter count remain aligned under the approved persistence rule. This is a pinned-source comparison only; no runtime assertion or simulation has been executed.
- Latest commit `1b64547e523790dfec57c0437afe0d562acce569` has no associated `push` workflow runs returned by GitHub. Therefore no CI test result exists for that commit.

- Fixed a forced-Scatter deadlock hazard found in the pinned SDK's `force_special_board`: it selects each eligible reel at most once, so a 7-reel game cannot force 8 Scatters. Removed the impossible 8-Scatter key from all forced-freegame distributions. Verified both provisional BR0 and FR0 strips contain Scatter stops on all seven reels. Added a regression assertion that every forced Scatter count is within 4..num_reels. Runtime execution remains pending.
- Latest verified validation-note commit: `7666653c06b835ba5cfc66dc6b0764fabe5b12a3` (includes the Scatter/Free Spin lifecycle audit above).

- Found and fixed a validation-source mismatch: the SDK compatibility workflow previously copied `sdk/violent_night`, while the actively maintained Stake upload package is `stake-upload/math-sdk/games/violent_night`. Those copies differed in `game_config.py`, `game_executables.py`, `run.py`, and the regression tests, so prior CI would not have exercised the exact upload candidate. The workflow now watches the upload-package paths and copies that exact directory into the pinned SDK checkout. The workflow edit itself is committed; a new Actions result has not yet been returned, so runtime validation remains pending.

## Next gates
1. Resolve CI queue / obtain runnable pinned SDK environment.
2. Run adapter tests and repair actual runtime errors.
3. Verify book event order and payout metadata against SDK/Web SDK.
4. Calibrate each mode and generate SDK-produced publish artifacts.
5. Fork the pinned Web SDK app, apply the retrigger patch using the confirmed RGS mode key, integrate art and RGS lifecycle.
6. Build, replay generated books, stage in RGS, and validate upload package.

Source inspection and source commits are not runtime test results. Do not mark any pending gate complete without recorded output.
