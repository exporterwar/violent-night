# Web SDK integration patch — pinned cluster app

## Upstream base
Repository: `engineio/web-sdk`
Commit: `1843d60cedb94b390e641b563f32ad64353bec5e`
App: `apps/cluster`

## Why a patch is required
The pinned `src/game/bookEventHandlerMap.ts` handles `freeSpinRetrigger` by always broadcasting `globalMultiplierUpdate(multiplier: 1)`. Approved Super Free Spins carry the multiplier across retriggers; regular Bonus resets to 1x.

## Apply
1. Fork/copy the complete pinned `apps/cluster` app and required monorepo workspace packages.
2. In `src/game/bookEventHandlerMap.ts`, replace only the `freeSpinRetrigger` property with the exact handler fragment in `patches/freeSpinRetrigger.handler.ts`.
3. Preserve the upstream `animateSymbols({ positions })` helper and imports, including `stateBet`.
4. Replace `SUPER_FREE_SPINS` with the exact RGS bet-mode key confirmed by provider/Studio. It is not known yet; the literal is a placeholder and must not ship.
5. Update provider/game IDs only from confirmed configuration.
6. Replace sample symbols/artwork and update `assets.ts`, `types.ts`, symbol renderers, paytable and game presentation together.
7. Run pinned monorepo lint, typecheck, production build, then replay Math SDK books for every mode.

## Release blockers
This is a targeted source patch, not a complete Web SDK application or build. Sample assets and IDs are not VIOLENT NIGHT assets/IDs. No RGS configuration, frontend build, or Studio acceptance is included. Do not upload this patch as the frontend build.
