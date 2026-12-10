import type { BookEventContext, BookEventOfType } from './typesBookEvent';
import { stateBet } from 'state-shared';
import { stateGame } from './stateGame.svelte';
import { eventEmitter } from './eventEmitter';

/**
 * VIOLENT NIGHT custom free-spin retrigger handler.
 *
 * Pinned SDK's stock handler resets globalMultiplier to 1 on every retrigger.
 * Approved rules require regular Bonus to reset, but Super Free Spins to carry
 * forward its current multiplier. This handler replaces only that reset block;
 * the rest of the stock retrigger animation/lifecycle stays unchanged.
 *
 * IMPORTANT: map SUPER_FREE_SPINS to the exact RGS bet-mode key configured for
 * this title after provider/Studio configuration is known. Do not guess it.
 */
export async function handleViolentNightFreeSpinRetrigger(
  bookEvent: BookEventOfType<'freeSpinRetrigger'>,
  context: BookEventContext,
) {
  const superModeKeys = new Set(['SUPER_FREE_SPINS']);
  const isSuperFreeSpins = superModeKeys.has(stateBet.activeBetModeKey);

  eventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_scatter_win_v2' });
  eventEmitter.broadcast({
    type: 'animateSymbols',
    positions: bookEvent.positions,
  });
  await eventEmitter.broadcastAsync({ type: 'uiHide' });
  await eventEmitter.broadcastAsync({ type: 'transition' });
  eventEmitter.broadcast({ type: 'freeSpinIntroShow' });
  await eventEmitter.broadcastAsync({
    type: 'freeSpinIntroUpdate',
    totalFreeSpins: bookEvent.totalFs,
  });
  stateGame.gameType = 'freegame';
  eventEmitter.broadcast({ type: 'freeSpinIntroHide' });
  eventEmitter.broadcast({ type: 'boardFrameGlowShow' });
  eventEmitter.broadcast({ type: 'globalMultiplierShow' });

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
}
