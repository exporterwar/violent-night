# Web SDK integration status — VIOLENT NIGHT

Owner-approved Q15 and Q17 require Natural/Regular and Super Free Spins multipliers to persist across retriggers. The pinned stock handler resets the multiplier during retrigger playback, so the integration patch removes that reset for every mode. The initial Free Spin trigger remains responsible for setting the mode's starting multiplier (1× or 2×).

The source fragment in patches/freeSpinRetrigger.handler.ts documents the intended handler change. It is **not a drop-in patch or a complete Web SDK app**.

Release blockers:
- Confirm the exact provider/RGS bet-mode key for Super Free Spins; SUPER_FREE_SPINS is only a placeholder.
- Replace sample sound identifiers with VIOLENT NIGHT assets and verify event choreography against the final game UI.
- Apply the no-reset retrigger handler in the pinned Web SDK source, then run typecheck, tests and production build.
- Verify generated-book playback and multiplier display in the provider's staging/RGS environment.

Do not treat this folder as a built or upload-ready frontend.
