# Project Status and Game Specification

Last updated: 2026-12-10

This file deliberately separates user-confirmed parameters from design proposals. A proposal must not be treated as an approved mechanic until it is explicitly accepted.

## 1. Confirmed parameters

| Item | Confirmed value |
|---|---|
| Game title | VIOLENT NIGHT |
| Grid | 7 columns × 7 rows (49 cells) |
| Pay mechanic | Cluster Pays |
| Target RTP | 96.5% (per-mode target pending math validation) |
| Maximum win | 50,000× |
| Bonus multiplier at entry | 2× |
| Bonus Buy price | 100× base bet |
| Super Spin 1 starting multiplier | 32× |
| Super Spin 2 starting multiplier | 128× |
| Super Spin 1 price | 250× base bet |
| Super Spin 2 price | 1,000× base bet |
| Super Spin 1 multiplier progression | Starts at 32× across the full 7×7 grid; after a winning spin, doubles for the next spin |
| Super Spin 2 multiplier progression | Starts at 128× across the full 7×7 grid; after a winning spin, doubles for the next spin |
| Super Spin multiplier ceiling | 512× for both Super Spins; further winning spins remain at 512× |
| Super Spin continuation | Any winning connection in a spin continues the sequence; no winning connection ends it |
| Super Spin max win | 50,000× cumulative awarded winnings; reaching the cap ends the sequence |

### Special-bet distinction

- Bonus Buy is a separate feature purchase priced at 100× base bet.
- Super Spin 1 and Super Spin 2 are separate special-spin concepts.
- 32× and 128× refer to their intended starting game multipliers, **not** to the price of the special bets.
- Super Spin 1 price is owner-approved at 250× base bet; Super Spin 2 at 1,000× base bet.

## 2. Repository and source-audit status

- GitHub repository: `exporterwar/violent-night`, public, default branch `main`.
- Initial project docs, agent instructions, setup guidance, release checklist and issue queue have been committed.
- Math SDK source snapshot inspected: `141b4e89065ac4400769709a919259a923430c4d`.
- Web SDK source snapshot inspected: `1843d60cedb94b390e641b563f32ad64353bec5e`.
- Source-level findings and caveats are in `docs/SDK_SOURCE_AUDIT.md` and `docs/SDK_MAPPING.md`.
- Neither SDK has been installed or executed in this environment. No frontend build, RGS staging test or Studio upload has been performed.
- The Python math engine and seeded Monte Carlo simulations are being exercised by GitHub Actions. Current board weights/paytable remain provisional; diagnostic output is not RTP certification.
- Open GitHub work items are tracked in the repository issue queue.

## 3. Not yet approved / must be specified

The following are not locked:

- Exact symbol set, symbol weights and paytable.
- Minimum cluster size and adjacency rules.
- Final approval of cascade/tumble behavior, refill details and evaluation sequence.
- Wild, Scatter and multiplier-symbol behavior.
- Exact Bonus and Super Bonus trigger thresholds and awarded spins.
- Retrigger rules and bonus multiplier progression/carry rules.
- Whether Bonus Buy triggers the regular Bonus, Super Bonus, or another defined feature.
- Bonus Chaser trigger, collection, award and retrigger behavior.
- Final approval of the current Super Spin board-generation and cascade interpretation against the complete game design.
- Per-mode RTP targets and mode identifiers.
- Final confirmation of max-win accounting basis across every paid mode.
- Volatility, hit frequency, feature frequency and max-win probability acceptance targets.

## 4. Earlier design ideas — proposals only

These ideas were discussed but have **not** been approved as final rules:

- A minimum cluster of 5 matching symbols, with orthogonal adjacency only.
- Four low-value and four high-value symbols, plus Wild, Scatter and multiplier symbols.
- Cascading tumbles after a winning cluster.
- Example scatter awards such as 3 scatters for 10 spins, 4 for 15 spins and 5+ for 20 spins.
- A Bonus Chaser symbol that could award extra spins after collecting a defined count.
- Super Spin 1 using selected/random multiplier positions and Super Spin 2 applying a multiplier across the board.

Do not implement these without confirmation and math review.

## 5. Decisions required before math acceptance

1. Approve the complete symbol set and paytable.
2. Finalize cluster evaluation, adjacency and tumble order.
3. Define regular Bonus, Super Bonus and retrigger rules.
4. Define Bonus Chaser precisely.
5. Validate the current full-grid Super Spin multiplier integration against final cascade and display rules.
6. Define what Bonus Buy purchases.
7. Define the paid cost and RTP target for each mode.
8. Define the max-win accounting basis and statistical acceptance criteria.

## 6. Change control

When a decision is approved, update this document and record the change in the commit message. Do not silently convert a proposal into a confirmed rule.
