# Web SDK integration status — VIOLENT NIGHT

The pinned Web SDK's stock `freeSpinRetrigger` handler resets the global multiplier to 1. VIOLENT NIGHT requires that reset for Regular Bonus, but not for Super Free Spins.

The source fragment in `patches/freeSpinRetrigger.handler.ts` documents the intended conditional behavior. It is **not a drop-in patch or a complete Web SDK app**.

Release blockers:
- Confirm the exact provider/RGS bet-mode key for Super Free Spins; `SUPER_FREE_SPINS` is only a placeholder.
- Replace sample sound identifiers with VIOLENT NIGHT assets and verify the event choreography against the final game UI.
- Apply the conditional reset in the pinned Web SDK source, then run typecheck, tests, and production build.
- Verify book playback in the provider's staging/RGS environment.

Do not treat this folder as a built or upload-ready frontend.
