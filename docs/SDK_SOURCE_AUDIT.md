# SDK Source Audit — VIOLENT NIGHT

Checked: 2026-12-10  
Scope: official documentation plus direct inspection of the public Math SDK and Web SDK source at the exact commits recorded below. No SDK was cloned, installed, or executed in this session.

## 1. Pinned source snapshots inspected

| Repository | Branch inspected | Commit SHA | Commit date |
|---|---|---|---|
| Math SDK | `main` | `141b4e89065ac4400769709a919259a923430c4d` | 2026-11-02 |
| Web SDK | `main` | `1843d60cedb94b390e641b563f32ad64353bec5e` | 2025-11-27 |

These are reproducible audit snapshots, not a claim that they are immutable release tags or a compatibility-certified SDK pair. Recheck upstream before implementation or publishing.

## 2. Primary official documentation

| Area | Official source | Verified information |
|---|---|---|
| Engine overview | https://stake-engine.com/docs | A game is published as precomputed math outcomes plus a browser frontend; SDKs are optional if accepted file formats are met. |
| Math SDK overview | https://stake-engine.com/docs/math | Python framework for game rules, simulations, payout distributions, lookup tables and compressed game files. |
| Math SDK setup | https://stake-engine.com/docs/math/setup | Python 3.12+ and pip; Rust/Cargo when the optimization algorithm is used. |
| Math SDK quick start | https://stake-engine.com/docs/math/quick-start | Per-game `run.py`; output under `library/publish_files/`; format checks are run by `utils/rgs_verification.py`. |
| Math SDK directory | https://stake-engine.com/docs/math/sdk-directory | `games/0_0_cluster` is the cascading cluster sample; `games/template` is the starting template. |
| RGS | https://stake-engine.com/docs/rgs | Wallet authentication, play and end-round lifecycle; mode/cost and bet validation contracts. |
| Math SDK source | https://github.com/engineio/math-sdk | Exact snapshot above inspected. |
| Web SDK source | https://github.com/engineio/web-sdk | Exact snapshot above inspected. |

## 3. Math SDK source findings

### 3.1 Template and cluster sample

At Math SDK commit `141b4e89065ac4400769709a919259a923430c4d`, the relevant files are:

- `games/template/game_config.py`
- `games/template/game_executables.py`
- `games/template/game_calculations.py`
- `games/template/game_events.py`
- `games/template/gamestate.py`
- `games/template/run.py`
- `games/0_0_cluster/game_config.py`
- `games/0_0_cluster/game_calculations.py`
- `games/0_0_cluster/game_events.py`
- `games/0_0_cluster/game_executables.py`
- `games/0_0_cluster/gamestate.py`
- `games/0_0_cluster/run.py`

The cluster sample's `GameConfig` sets 7 reels and 7 rows per reel, uses `win_type = "cluster"`, and configures a sample paytable and sample bet modes. **Do not copy its game balance:** its source sets a 5,000x win cap, 96.70% RTP, sample symbol tiers/paytable, scatter triggers and a bonus mode cost of 200. Those values are not VIOLENT NIGHT approvals.

The sample's `readme.txt` says clusters of 5 or more like-symbols are removed and symbols above fall to fill spaces. It describes Scatter/Wild in base game and grid-position multipliers in free game. These are sample mechanics only; the owner has not approved them for VIOLENT NIGHT.

### 3.2 Exact cluster calculation behavior

`src/calculations/cluster.py` implements neighbor traversal in four directions: previous/next reel and previous/next row. Its matching logic accepts the original symbol name or a symbol carrying the configured Wild attribute. The function `get_clusters` returns clusters of size at least one; the sample's configured paytable determines which sizes pay.

This is evidence about the SDK sample implementation, not an approved VIOLENT NIGHT cluster rule. If the project uses this calculation path, the chosen minimum cluster size and Wild behavior still need explicit configuration/product approval and tests.

### 3.3 Sample grid-multiplier behavior

`games/0_0_cluster/game_calculations.py` defines `evaluate_clusters_with_grid`. For each paying cluster it sums the position multipliers at winning positions, floors that aggregate at 1, then multiplies the paytable amount by that aggregate and the global multiplier. It emits `winInfo` metadata including `globalMult`, `clusterMult`, `winWithoutMult` and an overlay position.

`games/0_0_cluster/game_executables.py` initializes position multipliers to zero. In its free-game update path, positions participating in wins are activated at 1 and incremented for later wins, bounded by `maximum_board_mult`. The sample therefore has a specific position-multiplier accumulation model; it must not be assumed to be the intended 32x/128x Super Spin design.

### 3.4 Sample round sequence

`games/0_0_cluster/gamestate.py`:
- resets the book and draws a board for each spin;
- evaluates clusters and emits tumble-win events;
- tumbles and re-evaluates while there is a win and the win cap has not been triggered;
- ends the tumble sequence;
- checks and runs free games when the configured condition/trigger succeeds;
- evaluates the final win and repeats if required.

The free-game loop updates the free-spin counter, draws a board, emits grid multiplier updates, evaluates/tumbles wins, updates position multipliers and checks retriggers. This is a sample execution order, not an approved VIOLENT NIGHT feature specification.

### 3.5 Math SDK setup and output

The current setup docs specify Python 3.12+ and pip. Rust/Cargo is needed only if using the optimization algorithm. The documented setup uses `make setup`; the Windows activation example is `env\\Scripts\\activate.bat`. The documented test command is `make test`. The quick start documents `make run GAME=<game_id>`, publishing files under `library/publish_files/`, and format checks via `utils/rgs_verification.py`.

## 4. Web SDK source findings

At Web SDK commit `1843d60cedb94b390e641b563f32ad64353bec5e`:

- Root `package.json` requires Node `>=22.16.0` and declares `pnpm@10.5.0`.
- The README identifies Svelte 5, PixiJS 8 and TurboRepo.
- `apps/cluster` is a dedicated cluster-game frontend app.
- `apps/cluster/src/game/typesBookEvent.ts` defines typed book events including `reveal`, `winInfo`, `updateTumbleWin`, `setTotalWin`, `freeSpinTrigger`, `updateFreeSpin`, `updateGlobalMult`, `freeSpinEnd`, `tumbleBoard`, `finalWin`, `setWin`, `updateGrid`, `freeSpinRetrigger` and a bonus snapshot event.
- `apps/cluster/src/game/bookEventHandlerMap.ts` maps those event types to UI/animation behavior. The frontend plays the supplied book events; it is not the authority for generating payouts.
- `apps/cluster/src/game/utils.ts` uses `createPlayBookUtils` and `playBookEvents` to process the event stream and includes a resumable-bet snapshot helper.

The exact app package declares Svelte 5.20.5, Vite 6.2.0 and SvelteKit 2.17.3 at this snapshot. This is source evidence, not a recommendation to independently pin transitive dependencies; the upstream lockfile remains authoritative.

## 5. RGS lifecycle facts to verify at integration

The RGS documentation describes authentication before play, wallet play and round completion; non-zero payout rounds require end-round completion, while zero-payout rounds may auto-complete. It also documents active-round recovery and bet-mode cost multipliers. Treat the live RGS schema and staging responses as authoritative during integration. Do not hardcode `rgs_url`, session IDs or credentials.

## 6. VIOLENT NIGHT implementation implications

1. A 7×7 grid aligns dimensionally with the Math SDK cluster sample, but this does not make its balance or features reusable.
2. The SDK cluster evaluator is orthogonal-neighbor based in the inspected snapshot. Product approval is still required before adopting it.
3. The sample has a position-multiplier model and a global multiplier path; this is not evidence that 32x/128x Super Spins can be implemented by simply setting either field.
4. The Web SDK cluster app already has event types and handlers for cluster wins, tumble boards, grid multipliers and free spins. Exact game-specific event compatibility must be checked against the chosen math event output.
5. Bonus Buy and Super Spin purchase modes must be represented using actual configured bet-mode costs. The display multiplier is not automatically the mode cost.
6. The 50,000x cap requires an explicit denominator and mode-cost policy before math can be validated.

## 7. Unresolved / not executed

- No Math SDK or Web SDK repository was cloned or run in this environment.
- No Python/Node dependencies were installed.
- No SDK unit tests, simulations, optimization, frontend build, RGS staging test or Studio upload was executed.
- No SDK release tag or compatibility certification was established; the SHAs above are inspected branch snapshots.
- Exact game-specific mode configuration, payout accounting, 50,000x cap denominator and feature rules remain owner decisions.

## 8. Source links

- https://stake-engine.com/docs
- https://stake-engine.com/docs/math
- https://stake-engine.com/docs/math/setup
- https://stake-engine.com/docs/math/quick-start
- https://stake-engine.com/docs/math/sdk-directory
- https://stake-engine.com/docs/rgs
- https://github.com/engineio/math-sdk/tree/141b4e89065ac4400769709a919259a923430c4d
- https://github.com/engineio/web-sdk/tree/1843d60cedb94b390e641b563f32ad64353bec5e
