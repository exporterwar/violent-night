# Math ↔ Web SDK event contract

Pinned sources:
- Math SDK: `engineio/math-sdk@141b4e89065ac4400769709a919259a923430c4d`
- Web SDK: `engineio/web-sdk@1843d60cedb94b390e641b563f32ad64353bec5e`

## Verified standard events
The Web SDK cluster app declares and handles `reveal`, `winInfo`, `updateTumbleWin`, `setTotalWin`, `freeSpinTrigger`, `updateFreeSpin`, `updateGlobalMult`, `freeSpinEnd`, `tumbleBoard`, `finalWin`, `setWin`, and `freeSpinRetrigger`.

The Math SDK emits matching event names for reveal, win info, tumble, free-spin trigger/retrigger, free-spin counter, global multiplier, and end-of-feature events.

## Implemented in this pass
- Removed the unsupported custom `violentNightBonusMultiplier` event from the Math SDK adapter.
- Added standard `updateGlobalMult` event emission for every settled winning connection, in the same ascending base-payout order as the approved progression.
- The event's `globalMult` value is the multiplier actually applied to that connection.

## Required Web SDK fork
The pinned cluster app's default `freeSpinRetrigger` handler updates the displayed global multiplier to `1`. This is correct for the regular Bonus but violates the approved Super Free Spins carry-forward rule. The custom app handler must distinguish `super_free_spins` and preserve the current multiplier for that mode, while resetting regular Bonus to `1`.

The sample cluster app also contains sample provider/game IDs, sample paytable, and sample assets. It is a starting point only; do not upload it unchanged.

## Not yet certified
- Runtime event order and playback against generated book samples.
- Simultaneous multi-cluster win amount display and multiplier animation.
- Scatter overlay/position parity across padded boards.
- Frontend handling of the exact game modes and retrigger counter.
