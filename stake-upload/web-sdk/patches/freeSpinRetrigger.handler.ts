/**
 * Replace the pinned apps/cluster/src/game/bookEventHandlerMap.ts
 * freeSpinRetrigger property with this handler body.
 *
 * The surrounding module already defines animateSymbols(), eventEmitter,
 * stateGame and stateBet. Keep those pinned imports/helpers unchanged.
 *
 * Confirm the exact RGS bet-mode key with provider/Studio before release.
 * SUPER_FREE_SPINS is a deliberate placeholder, not a confirmed provider key.
 */
freeSpinRetrigger: async (bookEvent: BookEventOfType<'freeSpinRetrigger'>) => {
  eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_scatter_win_v2' });
  await animateSymbols({ positions: bookEvent.positions });

  eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_superfreespin' });
  await eventEmitter.broadcastAsync({ type: 'uiHide' });
  await eventEmitter.broadcastAsync({ type: 'transition' });
  eventEmitter.broadcast({ type: 'freeSpinIntroShow' });
  eventEmitter.broadcast({ type: 'soundOnce', name: 'jng_intro_fs' });
  eventEmitter.broadcast({ type: 'soundMusic', name: 'bgm_freespin' });
  await eventEmitter.broadcastAsync({
    type: 'freeSpinIntroUpdate',
    totalFreeSpins: bookEvent.totalFs,
  });
  stateGame.gameType = 'freegame';
  eventEmitter.broadcast({ type: 'freeSpinIntroHide' });
  eventEmitter.broadcast({ type: 'boardFrameGlowShow' });
  eventEmitter.broadcast({ type: 'globalMultiplierShow' });

  const isSuperFreeSpins = stateBet.activeBetModeKey === 'SUPER_FREE_SPINS';
  if (!isSuperFreeSpins) {
    await eventEmitter.broadcastAsync({
      type: 'globalMultiplierUpdate',
      multiplier: 1,
    });
  }

  eventEmitter.broadcast({ type: 'freeSpinCounterShow' });
  eventEmitter.broadcast({
    type: 'freeSpinCounterUpdate',
    current: undefined,
    total: bookEvent.totalFs,
  });
  await eventEmitter.broadcastAsync({ type: 'uiShow' });
},
