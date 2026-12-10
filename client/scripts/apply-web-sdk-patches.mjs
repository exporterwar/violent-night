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
const oldRetriggerSignature =
  "freeSpinRetrigger: async (bookEvent: BookEventOfType<'freeSpinTrigger'>) => {";
const newRetriggerSignature =
  "freeSpinRetrigger: async (bookEvent: BookEventOfType<'freeSpinRetrigger'>) => {";
const retriggerResetBlock = `\t\tawait eventEmitter.broadcastAsync({
\t\t\ttype: 'globalMultiplierUpdate',
\t\t\tmultiplier: 1, // resets when multiplier === 1
\t\t});
`;

if (source.includes(initialMultiplierReplacement) || source.includes(newRetriggerSignature)) {
  throw new Error("VIOLENT NIGHT Web SDK patch is already applied; refusing a duplicate patch.");
}
if (!source.includes(initialMultiplierMarker)) {
  throw new Error("Pinned Web SDK freeSpinTrigger multiplier reset marker was not found.");
}
const retriggerStart = source.indexOf(oldRetriggerSignature);
if (retriggerStart < 0) {
  throw new Error("Pinned Web SDK freeSpinRetrigger handler was not found.");
}
const retriggerEnd = source.indexOf(
  "updateFreeSpin: async (bookEvent: BookEventOfType<'updateFreeSpin'>) => {",
  retriggerStart,
);
if (retriggerEnd < 0) {
  throw new Error("Pinned Web SDK updateFreeSpin handler insertion point was not found.");
}

source = source.replace(initialMultiplierMarker, initialMultiplierReplacement);
const retriggerBlock = source.slice(retriggerStart, retriggerEnd);
if (!retriggerBlock.includes(retriggerResetBlock)) {
  throw new Error("Pinned Web SDK retrigger multiplier reset block was not found.");
}
const patchedRetriggerBlock = retriggerBlock
  .replace(oldRetriggerSignature, newRetriggerSignature)
  .replace(retriggerResetBlock, "");

source =
  source.slice(0, retriggerStart) +
  patchedRetriggerBlock +
  source.slice(retriggerEnd);

const finalStart = source.indexOf(newRetriggerSignature);
const finalEnd = source.indexOf(
  "updateFreeSpin: async (bookEvent: BookEventOfType<'updateFreeSpin'>) => {",
  finalStart,
);
const finalRetriggerBlock = source.slice(finalStart, finalEnd);
if (finalRetriggerBlock.includes("globalMultiplierUpdate")) {
  throw new Error("Super Free Spins retrigger must preserve the existing multiplier.");
}

await fs.writeFile(target, source, "utf8");
process.stdout.write(
  "Applied VIOLENT NIGHT Web SDK patch: Super Free Spins starts at 2x; retriggers preserve the active multiplier.\n",
);
