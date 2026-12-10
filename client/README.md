# VIOLENT NIGHT client — integration status

This directory currently contains a visual-only Svelte/Vite development mock.

## Current behavior

- The 7×7 board is populated with placeholder presentation symbols.
- Spin uses browser-side `Math.random()` and a short UI timeout.
- Credits and wager are local demo state only.
- No Stake Web SDK, RGS session, authenticated balance, server-authoritative outcome, event playback, reconnect, or settlement is connected.
- The displayed symbols and feature panels are not a representation of the approved math engine's outcome data.

## Build

```bash
npm install
npm run build
```

The Client Build workflow validates compilation only. The workflow intentionally does not configure npm caching because this directory does not yet contain a committed package-lock.json. A successful build must not be interpreted as gameplay integration or RGS readiness.

## Integration blockers

1. Pin and integrate the approved Stake Web SDK revision.
2. Replace local random spin/demo credits with authenticated RGS session and server-provided precomputed outcomes.
3. Implement typed event playback for reveal, wins, cascades, Free Spin entry/retrigger, multiplier updates and round completion.
4. Preserve Super Free Spins multiplier progression across retriggers in the UI state.
5. Add interrupted-round recovery, replay/reconnect and authoritative wallet settlement tests.
6. Complete provider bet-mode mapping and authorized staging validation.

Do not enable real-money play or represent this client as production-ready until those gates pass.
