# Web SDK integration patch — pinned cluster app

## Upstream base
Repository: `engineio/web-sdk`
Commit: `1843d60cedb94b390e641b563f32ad64353bec5e`
App: `apps/cluster`
Runtime observed in its package: Svelte 5.20.5, Vite 6.2.0, SvelteKit 2.17.3, Pixi-Svelte workspace packages.

## Why a patch is required
The pinned `src/game/bookEventHandlerMap.ts` handles `freeSpinRetrigger` by always broadcasting `globalMultiplierUpdate(multiplier: 1)`. The approved Super Free Spins mode carries its multiplier across retriggers. The regular Bonus resets to 1x.

## Patch file
`patches/handleViolentNightFreeSpinRetrigger.ts` contains the replacement retrigger handler. It preserves the current multiplier for the configured Super Free Spins bet-mode key and resets regular Bonus.

## Integration instructions
1. Fork/copy the complete pinned `apps/cluster` application and required monorepo workspace packages from the exact upstream commit.
2. Keep the upstream app lifecycle, RGS request client, bet state, book event dispatcher, Pixi components and Svelte setup.
3. Replace only the `freeSpinRetrigger` handler body in `src/game/bookEventHandlerMap.ts` with the helper in the patch file; adapt imports to the existing local file.
4. Replace `SUPER_FREE_SPINS` with the exact RGS bet-mode key after it is assigned in provider/Studio configuration. Do not infer this from a display label.
5. Add the actual VIOLENT NIGHT symbol assets and update `src/game/assets.ts`, `types.ts`, `utils.ts`, symbol rendering and paytable UI together. Existing sample assets are not VIOLENT NIGHT assets.
6. Update providerName/gameName/gameID and betModes only from confirmed provider configuration. Do not ship sample IDs.
7. Run lint, typecheck and production build from the pinned monorepo, then replay real Math SDK books for every bet mode.

## Critical review notes
- The handler is an integration patch, not a complete Web SDK app.
- The `animateSymbols` event above is illustrative and must be adapted to the pinned app's actual helper `animateSymbols({ positions })` before compile; do not copy it verbatim without that adjustment.
- Bet-mode key is unresolved; placeholder key is intentionally explicit.
- No production symbol artwork has been created or integrated.
- No RGS credentials/session or provider configuration is included.
- Do not upload this patch as the frontend build.
