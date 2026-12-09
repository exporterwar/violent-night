# VIOLENT NIGHT — Open Technical Decisions

The owner-approved V1 gameplay specification is [OWNER_APPROVED_RULESET.md](OWNER_APPROVED_RULESET.md). It is authoritative over older provisional notes. All gameplay decisions captured there are locked and must not be reopened as product questions.

## Remaining technical blockers

### T-01. Player-controlled Bonus Chaser stop
Chaser costs 4× base bet, persists through no-win boards, and ends only when the player disables it or its 10,000× payout cap is reached. Stake Engine math publication uses precomputed finite outcomes selected by RGS lookup-table weights. The pinned SDK/RGS contract has not been verified to support a paid feature whose outcome length and payout depend on a player stop decision. Do not publish a normal fixed Chaser mode or invent client-side settlement. Verify a supported choice/continuation mechanism first.

### T-02. Per-mode math and accounting
Target RTP is 96.5%, not achieved. Regular Bonus Buy costs 50×; Super Free Spins costs 100×; Chaser costs 4×. Overall max win is 50,000× base bet; Chaser has a separate 10,000× base-bet payout cap. Generate discrete books and optimized LUTs; calculate exact RTP and max-win probability from final weights. Provisional reels, weights and paytable are not calibrated.

### T-03. Pinned SDK runtime
Verify exact interfaces in Math SDK `141b4e89065ac4400769709a919259a923430c4d` and Web SDK `1843d60cedb94b390e641b563f32ad64353bec5e` in an environment with source access. Run SDK-native lifecycle tests and official format checks.

### T-04. Scatter parity
Python tracks unique Scatters across the initial board and every cascade. Verify SDK parity for cumulative per-spin counts, reset between spins and post-cascade trigger timing.

### T-05. Event contract and frontend
Map every emitted event to pinned Web SDK event types and handlers. Frontend must replay authoritative book events only.

### T-06. RGS staging and release
Test authenticate, play, end-round, mode costs, reconnect/replay and wallet settlement in authorized staging. Verify `index.json`, per-mode LUT CSV and JSONL/Zstandard books before Studio submission.

## Release gates
- Never copy sample-game paytable, reels, quotas or mechanics.
- Never claim RTP certification, exact rare-event probability, RGS compatibility, Studio acceptance or production readiness without reproducible evidence.
- Resolve T-01 before including Chaser as a production paid mode.
