# VIOLENT NIGHT — Open Decision Register

This register contains product decisions that must come from the owner. No item below is approved merely because it is listed here.

## Locked parameters (reference only)

- Game: VIOLENT NIGHT
- Grid: 7 columns × 7 rows
- Mechanic: Cluster Pays
- Target RTP: 96.5% (per-mode target to be confirmed)
- Maximum win: 50,000×
- Bonus entry multiplier: 2×
- Bonus Buy price: 100× base bet; awards 10 Free Spins.
- Bonus Chaser price: 4× base bet; awards 10 Free Spins.
- Natural Scatter trigger: 4 Scatters award 10 Free Spins.
- During Free Spins, every additional group of 3 Scatters awards 5 extra Free Spins.
- Super Spin 1 starting multiplier: 32×
- Super Spin 2 starting multiplier: 128×
- Super Spin 1 purchase price: 250× base bet.
- Super Spin 2 purchase price: 1,000× base bet.
- The 32× and 128× values are game multipliers, not purchase prices.
- Super Spin 1 applies its current multiplier across the full 7×7 grid, starting at 32×. A winning connection doubles the multiplier for the next spin; without a winning connection, the multiplier stays unchanged.
- Super Spin 2 uses the same full-grid, connection-based doubling rule, starting at 128×.
- Both Super Spins continue while each spin produces a winning connection; a spin without a winning connection ends the sequence. A winning connection doubles the multiplier for the next spin, capped at 512×. Winning connections continue at 512× without further multiplier growth. Reaching 50,000× cumulative awarded winnings ends the sequence immediately.

## Priority 0 — Required before math implementation

### D-01. Symbol inventory and paytable
Choose every regular and special symbol, the number of symbol tiers, and the payout values for each valid cluster size. Define whether payout values are fixed multipliers or another representation.

### D-02. Cluster definition
Choose the minimum cluster size and adjacency rule (for example, orthogonal-only or diagonal-inclusive). Define whether one symbol can belong to more than one winning cluster in the same evaluation.

### D-03. Cascade/refill sequence
Confirm whether wins tumble/cascade. Specify the exact sequence: evaluate, award, remove, refill, re-evaluate, and when the round ends. Define simultaneous-win handling.

### D-04. Wild rules
Define which symbols Wild substitutes for, whether it can appear in every mode, and how it interacts with Scatter, multiplier symbols and cluster awards.

### D-05. Scatter and base feature triggers
**Partially approved:** 4 Scatters award 10 Free Spins on a natural trigger. During Free Spins, every additional group/event of 3 Scatters awards 5 extra Free Spins. Still define Scatter position rules, whether counts are evaluated per board or across cascades, and simultaneous/repeated trigger handling.

### D-06. Bonus and Super Bonus
Define the trigger condition, initial spins, differences between Bonus and Super Bonus, and whether a direct trigger is possible.

### D-07. Retrigger and multiplier progression
**Partially approved:** During Free Spins, every additional 3 Scatters awards 5 extra Free Spins. Still define whether the 3-Scatter condition is per board or cumulative across cascades, whether multiple awards can occur on one board, maximum Free Spins, and bonus multiplier start/increment/reset and scope.

### D-08. Bonus Chaser
**Partially approved:** Bonus Chaser is retained as a paid feature priced at 4× Base Bet and awards 10 Free Spins. Still define its trigger/purchase UX and how the paid feature enters the same Free Spins state. Do not infer a separate collection threshold. The legacy code mechanic (collect 5 Chaser symbols → 3 extra Free Spins) is not approved by this decision and must not be conflated with the paid Bonus Chaser.

### D-09. Bonus Buy award
**Partially approved:** 100× Base Bet awards 10 Free Spins. Still define whether the purchased round uses the same multiplier and retrigger rules as a naturally triggered round, and how its entry state is represented in the SDK.

### D-10. Super Spin 1 mechanics
The full-grid 32× starting multiplier, connection-driven doubling, 512× multiplier ceiling, continue-on-win/stop-on-no-win rule and 50,000× max-win stop are approved. Remaining board-generation and exact cascade/settlement details must be specified.

### D-11. Super Spin 2 mechanics
The full-grid 128× starting multiplier, connection-driven doubling, 512× multiplier ceiling, continue-on-win/stop-on-no-win rule and 50,000× max-win stop are approved. Remaining board-generation and exact cascade/settlement details must be specified.

### D-12. Mode prices and accounting
Super Spin 1 price (250×) and Super Spin 2 price (1,000×) are approved. Confirm RTP accounting for each paid mode and whether the 50,000× cap is measured against base bet or total player debit. Specify whether 96% RTP is required for each mode independently, for the base game only, or for a defined weighted portfolio. Define whether 50,000× is measured against base bet or total player debit after the mode cost multiplier.

## Priority 1 — Required before math acceptance

### D-13. Statistical acceptance targets
Set acceptable hit frequency, base-game RTP contribution, feature RTP contribution, bonus frequency, volatility metric(s), maximum-win probability and any other review thresholds.

### D-14. Feature interaction matrix
Define which features can occur together, which are mutually exclusive, and the order of precedence when multiple special symbols/features trigger.

### D-15. Round and payout display rules
Confirm whether displayed win amounts are per cascade, per spin, per feature or total round; define rounding and any display requirements.

## Historical proposals — not approved

The following were discussed as examples only:
- 5-symbol minimum clusters and orthogonal adjacency.
- Four low-value and four high-value symbols.
- Example Scatter awards of 3/4/5+ symbols for 10/15/20 spins.
- Bonus Chaser collection after a fixed count (historical proposal only; not approved).
- Random/selected multiplier positions for Super Spin 1 and full-grid multiplier application for Super Spin 2.

None of these is an approved rule. Do not implement them without explicit owner approval.

## Decision process

For each decision:
1. Record the owner's exact approved rule.
2. Update `docs/PROJECT_STATUS.md` and this register.
3. Add the decision date and a focused commit.
4. Map the rule to the pinned SDK source and required tests.
5. Only then implement math behavior.
