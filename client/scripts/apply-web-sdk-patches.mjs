import fs from "node:fs/promises";
import process from "node:process";

const target = process.argv[2];
if (!target) {
  throw new Error(
    "Usage: node apply-web-sdk-patches.mjs <path-to-apps/cluster/src/game/bookEventHandlerMap.ts>",
  );
}

let source = await fs.readFile(target, "utf8");

const initialMultiplierMarker = "multiplier: 1, // resets when multiplier === 1";
const initialMultiplierReplacement =
  "multiplier: stateBet.activeBetModeKey === 'super_free_spins' ? 2 : 1, // VIOLENT NIGHT Super Free Spins starts at 2x";

if (source.includes("freeSpinRetrigger: async")) {
  throw new Error("VIOLENT NIGHT Web SDK patch is already applied; refusing a duplicate patch.");
}
if (!source.includes(initialMultiplierMarker)) {
  throw new Error("Pinned Web SDK freeSpinTrigger multiplier reset marker was not found.");
}
if (!source.includes("\tupdateFreeSpin: async (bookEvent: BookEventOfType<'updateFreeSpin'>) => {")) {
  throw new Error("Pinned Web SDK updateFreeSpin handler insertion point was not found.");
}

source = source.replace(initialMultiplierMarker, initialMultiplierReplacement);

const retriggerHandler = `\tfreeSpinRetrigger: async (bookEvent: BookEventOfType<'freeSpinRetrigger'>) => {
\t\t// The math SDK emits a distinct freeSpinRetrigger event. Preserve the
\t\t// current global multiplier: regular modes have already emitted a
\t\t// reset-to-1 updateGlobalMult event; Super Free Spins emits no reset.
\t\teventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_scatter_win_v2' });
\t\tawait animateSymbols({ positions: bookEvent.positions });
\t\teventEmitter.broadcast({ type: 'soundOnce', name: 'sfx_superfreespin' });
\t\tawait eventEmitter.broadcastAsync({ type: 'uiHide' });
\t\tawait eventEmitter.broadcastAsync({ type: 'transition' });
\t\teventEmitter.broadcast({ type: 'freeSpinIntroShow' });
\t\teventEmitter.broadcast({ type: 'soundOnce', name: 'jng_intro_fs' });
\t\teventEmitter.broadcast({ type: 'soundMusic', name: 'bgm_freespin' });
\t\tawait eventEmitter.broadcastAsync({
\t\t\ttype: 'freeSpinIntroUpdate',
\t\t\ttotalFreeSpins: bookEvent.totalFs,
\t\t});
\t\tstateGame.gameType = 'freegame';
\t\teventEmitter.broadcast({ type: 'freeSpinIntroHide' });
\t\teventEmitter.broadcast({ type: 'boardFrameGlowShow' });
\t\teventEmitter.broadcast({ type: 'globalMultiplierShow' });
\t\teventEmitter.broadcast({ type: 'freeSpinCounterShow' });
\t\teventEmitter.broadcast({
\t\t\ttype: 'freeSpinCounterUpdate',
\t\t\tcurrent: undefined,
\t\t\ttotal: bookEvent.totalFs,
\t\t});
\t\tawait eventEmitter.broadcastAsync({ type: 'uiShow' });
\t},
`;

source = source.replace(
  "\tupdateFreeSpin: async (bookEvent: BookEventOfType<'updateFreeSpin'>) => {",
  retriggerHandler +
    "\tupdateFreeSpin: async (bookEvent: BookEventOfType<'updateFreeSpin'>) => {",
);

if (!source.includes("freeSpinRetrigger: async")) {
  throw new Error("VIOLENT NIGHT freeSpinRetrigger handler patch failed.");
}

await fs.writeFile(target, source, "utf8");
process.stdout.write(
  "Applied VIOLENT NIGHT Web SDK patch: Super Free Spins starts at 2x; retriggers preserve the active multiplier.\n",
);
