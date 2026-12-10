# Bonus Chaser Diagnostic State Model

The approved Chaser purchase costs 4× base bet and starts on a fresh board with
a fresh 1× progression. The first winning connection activates progression
without a payout; the next connection pays at 2×, then subsequent connections
double to 512×. A no-win board leaves Chaser active.

The diagnostic settlement model in `violent_night.chaser` tracks cumulative
Chaser winning payouts separately from purchase cost. It clips the final
connection to the remaining 10,000× Chaser payout cap and ends the feature
when that cap is reached. A player stop is applied only after the current
cascade result has settled. A new purchase starts a clean state. Natural Bonus
has priority and discards the active Chaser progression.

**Integration boundary:** this module is a deterministic Python diagnostic
model. It does not implement a player-controlled stop in Stake Engine, does
not define a static-book paid mode, and does not establish RGS command,
pricing, or replay semantics. Chaser must remain excluded from SDK paid modes
until the pinned SDK/RGS contract supports and prices the stop decision.
