# SDK Mapping — VIOLENT NIGHT

Checked: 2026-12-10  
Inspected source snapshots:
- Math SDK `141b4e89065ac4400769709a919259a923430c4d`
- Web SDK `1843d60cedb94b390e641b563f32ad64353bec5e`

**Status vocabulary:** Verified = exact source/documentation path inspected; Owner decision = product rule not approved; Unresolved = exact integration/API behavior still needs testing.

| Requirement | Inspected source path / symbol | Test or next action | Status |
|---|---|---|---|
| 7×7 Cluster Pays board | Math SDK `games/0_0_cluster/game_config.py`: `num_reels=7`, `num_rows=[7] * num_reels` | Build VIOLENT NIGHT config with approved board dimensions; assert 7×7 shape. | SDK example verified; project config pending |
| Cluster adjacency | Math SDK `src/calculations/cluster.py`: `get_neighbours`, `in_cluster`, `get_clusters` | Unit tests for edge/corner, orthogonal-only connectivity, Wild matching and cluster partition. | SDK behavior verified; owner approval required |
| Minimum cluster size | Math SDK `games/0_0_cluster/readme.txt` describes sample clusters of 5+; `get_clusters` returns clusters size >=1 and paytable filters paid sizes. | Owner must approve VIOLENT NIGHT minimum and paytable. | Owner decision |
| Cascade/refill sequence | Math SDK `games/0_0_cluster/gamestate.py`: `run_spin`, `tumble_game_board`, repeated cluster evaluation; `src/calculations/cluster.py` | Deterministic tests for removal/refill order, repeat termination and win cap interruption. | Sample flow verified; owner decision |
| Symbol inventory/paytable/weights | Math SDK `games/0_0_cluster/game_config.py` sample `paytable`, `reels`, `special_symbols` | Create a new VIOLENT NIGHT config only after symbol and paytable approval. Never copy sample values. | Owner decision |
| Wild behavior | Math SDK `src/calculations/cluster.py` `in_cluster` accepts matching symbol or Wild attribute | Tests for approved substitution and interactions with other specials. | Sample Wild matching verified; owner decision |
| Scatter/Bonus triggers | Math SDK `games/0_0_cluster/game_config.py` `freespin_triggers`; `src/events/events.py` `fs_trigger_event` | Test each approved trigger threshold, positions and feature-state transition. | Owner decision |
| Bonus spins/retrigger | Math SDK `games/0_0_cluster/gamestate.py` `run_freespin`; `src/events/events.py` trigger events | Test spin accounting, retrigger limits and completion. | Sample flow verified; owner decision |
| 2× bonus-entry multiplier | Math SDK sample global multiplier path; exact project semantics not defined | Specify affected win scopes, timing, persistence and progression. | Value confirmed; owner decision |
| Bonus Chaser | No approved project rule | Define trigger, collection, award, persistence and retrigger semantics. | Owner decision |
| Bonus Buy 100× | Math SDK `src/config/betmode.py` / sample `BetMode` config; RGS bet-mode cost contract | Define awarded feature and ensure RGS mode cost is 100× only if the mode is configured that way. | Price confirmed; mapping pending |
| Super Spin 1 32× | Math SDK sample `evaluate_clusters_with_grid`, `global_multiplier`, `position_multipliers` | Do not assume sample grid multiplier semantics equal 32× feature. Define mechanic and test aggregation. | Starting multiplier confirmed; owner decision |
| Super Spin 2 128× | Same sample multiplier paths | Define placement/coverage/aggregation and test exact payout math. | Starting multiplier confirmed; owner decision |
| Super Spin purchase prices | RGS bet modes and Math SDK `BetMode.cost` | Price only after feature rules and per-mode math simulations. | Owner decision |
| 96% target RTP | Math SDK `run.py`, simulation/analysis pipeline, `utils/rgs_verification.py` | Simulate each paid mode and report exact mode RTP and weighted combined RTP. | Target confirmed; achieved RTP unverified |
| 50,000× max win | Math SDK config `wincap`, `BetMode.max_win`, payout events | Define whether multiplier is against base bet or total paid mode cost; test all modes. | Target confirmed; denominator unresolved |
| Outcome files | Math SDK `run.py`, `src/write_data/`, `library/publish_files/` | Run official format checks and verify Studio schema on generated assets. | SDK output path verified; not generated |
| Cluster frontend event contract | Web SDK `apps/cluster/src/game/typesBookEvent.ts` | Map every emitted math event to a compatible typed event. | Event types inspected; integration pending |
| Cluster frontend event handlers | Web SDK `apps/cluster/src/game/bookEventHandlerMap.ts` | Test full book playback and no missing handler for each emitted event. | Handler map inspected; integration pending |
| Frontend book playback | Web SDK `apps/cluster/src/game/utils.ts`: `createPlayBookUtils`, `playBookEvents`, `playBet` | Confirm RGS response-to-book adapter and reconnect flow. | Utility path inspected; integration pending |
| Reconnect snapshot | Web SDK `apps/cluster/src/game/utils.ts`: `convertTorResumableBet` | Test snapshots at each approved bonus/special-spin transition. | Sample helper inspected; project flow pending |
| RGS authentication/play/end-round | Official RGS docs: https://stake-engine.com/docs/rgs | Staging tests with actual schemas and wallet responses. | Docs referenced; staging untested |
| Bet/currency precision | Official RGS docs | Test min/max/step, six-decimal precision and currency formatting. | Docs referenced; staging untested |

## Important sample-game warning

The inspected Math SDK cluster sample is not VIOLENT NIGHT math. Its sample configuration uses a 5,000× cap, 96.70% RTP, sample paytable/reels/scatter thresholds and a bonus mode cost of 200. None of those values may be copied as project decisions.

The sample grid multiplier is also a specific mechanic: the inspected calculation sums per-position multiplier values for winning cells and applies the resulting cluster multiplier together with a global multiplier. The sample activates/increments positions during free games. This does not define the 32×/128× Super Spin design.

## Source links

- Math SDK pinned source: https://github.com/engineio/math-sdk/tree/141b4e89065ac4400769709a919259a923430c4d
- Cluster calculation: https://github.com/engineio/math-sdk/blob/141b4e89065ac4400769709a919259a923430c4d/src/calculations/cluster.py
- Cluster game config: https://github.com/engineio/math-sdk/blob/141b4e89065ac4400769709a919259a923430c4d/games/0_0_cluster/game_config.py
- Cluster state: https://github.com/engineio/math-sdk/blob/141b4e89065ac4400769709a919259a923430c4d/games/0_0_cluster/gamestate.py
- Web SDK pinned source: https://github.com/engineio/web-sdk/tree/1843d60cedb94b390e641b563f32ad64353bec5e
- Book event types: https://github.com/engineio/web-sdk/blob/1843d60cedb94b390e641b563f32ad64353bec5e/apps/cluster/src/game/typesBookEvent.ts
- Book event handlers: https://github.com/engineio/web-sdk/blob/1843d60cedb94b390e641b563f32ad64353bec5e/apps/cluster/src/game/bookEventHandlerMap.ts
- RGS: https://stake-engine.com/docs/rgs

## Completion gate

Do not mark an integration row complete until the exact source revision, runtime behavior and relevant test result are recorded. A source inspection alone does not prove the project integration works.


## Discrete outcome and Provably Fair architecture update

Official Stake Engine documentation confirms that the RGS selects a pre-generated outcome by lookup-table weight. The game must therefore be calibrated as a finite weighted outcome distribution, not only as a runtime random-board simulator.

- Required Studio assets: `index.json`, lookup-table CSV and zStandard-compressed JSONL books per mode.
- Each LUT row maps to its corresponding book by row order; payout multipliers must match exactly.
- Outcome probability is `row_weight / sum(all_mode_weights)`.
- Exact max-win probability is `sum(weights of max-win rows) / sum(all weights)`, calculated separately per paid mode.
- Provably Fair entropy/seed/nonce selects among published weighted outcomes; it does not establish the correctness of RTP or payout distribution.
- Implementation status and remaining gates: `docs/STAKE_ENGINE_OUTCOME_PIPELINE.md`.

Official references: https://stake-engine.com/docs/math/math-file-format and https://stake-engine.com/fair.
