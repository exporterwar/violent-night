# VIOLENT NIGHT — Open Technical Decisions

The owner-approved V1 gameplay specification is [OWNER_APPROVED_RULESET.md](OWNER_APPROVED_RULESET.md). Its gameplay decisions are locked and must not be reopened as product questions. Bonus Chaser is deferred to V2 and is not a V1 paid mode or release blocker.

## Remaining technical blockers

### T-01. SKULL paytable and symbol distribution
V1 has seven paying symbols (A, K, Q, J, MASK, RAVEN, SKULL) and one non-paying feature symbol (SCATTER). WILD is removed. SKULL is the highest-paying ordinary symbol, above RAVEN. Exact numeric cluster payout tiers and a starting SKULL weight have not been approved or calibrated. Do not invent values or transfer the removed WILD weight to SKULL. The old paytable and BR0/FR0 strips are stale and must not be used for V1 simulation or publishing.

### T-02. Per-mode math, RTP and accounting
Target RTP is 96.5%, not achieved. Base costs 1×; Regular Bonus Buy costs 50×; Super Free Spins costs 100×. Overall max win is 50,000× base bet. Generate discrete books and optimized integer-weight LUTs only after the gameplay implementation and Python↔SDK parity are verified. Calculate exact theoretical RTP and max-win probability from final weights. Provisional reels, weights and paytable are not calibrated.

### T-03. Pinned SDK runtime and source parity
Verify exact interfaces against Math SDK `141b4e89065ac4400769709a919259a923430c4d` and Web SDK `1843d60cedb94b390e641b563f32ad64353bec5e`. The latest inspected runtime workflow failed on the first Base Game round because the canonical reel strip still contains `W` after WILD registration was removed. Do not restore WILD or mechanically rename its reel stops to SKULL. Rebuild the symbol distribution only after the paytable/weight design is established.

### T-04. Deterministic cluster ordering and Scatter parity
Implement the approved canonical row-major position ordering (0-based grid index: row × 7 + column) consistently in Python and SDK. Verify unique Scatter identity across the initial board and all cascades, reset between spins, and evaluate Natural Bonus/retrigger conditions only after the relevant cascade chain completes.

### T-05. Event contract and frontend
Map every emitted event to the pinned Web SDK event types and handlers. The frontend must replay authoritative book events only. Verify multiplier, Scatter, cascade and Free Spin event metadata against generated books; the current visual client is not a complete RGS integration.

### T-06. RGS staging and release
Test authenticate, play, end-round, approved mode costs, reconnect/replay and wallet settlement in authorized staging. Verify `index.json`, per-mode LUT CSV and JSONL/Zstandard books, payout hashes, integer weight totals and provider mode keys before Studio submission.

## Release gates
- Never copy sample-game paytable, reels, quotas or mechanics.
- Never claim RTP certification, exact rare-event probability, RGS compatibility, Studio acceptance or production readiness without reproducible evidence.
- Do not generate or publish books/LUTs until the amended V1 symbol inventory, paytable, reel distribution and Python↔SDK parity are verified.
