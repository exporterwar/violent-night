# VIOLENT NIGHT V1 math baseline

Status: provisional implementation baseline; not balanced or production-approved.

## Locked product parameters
- 7x7 Cluster Pays board
- Target theoretical RTP: 96%
- Maximum win: 50,000x
- Bonus entry multiplier: 2x
- Bonus Buy price: 100x base bet
- Super Spin 1 starting multiplier: 32x
- Super Spin 2 starting multiplier: 128x

## Provisional defaults introduced to unblock development
- 5-symbol minimum cluster; orthogonal adjacency only.
- Six paying symbols: A, K, Q, J, MASK, RAVEN.
- Wild substitutes for paying symbols only, never Scatter or Chaser.
- Scatter and Chaser are non-paying special symbols.
- Ten free spins on standard Bonus entry.
- Maximum 20 cascades per paid spin as a safety bound.
- Paytable values are total-bet multipliers; highest eligible tier is used.
- Components are evaluated simultaneously and each is paid once per cascade.
- Round settlement is capped at 50,000x base bet.

## Not yet implemented or calibrated
- Scatter trigger thresholds and Super Bonus award.
- Retriggers and bonus multiplier progression.
- Bonus Chaser collection threshold and award.
- Super Spin board generation, multiplier placement/aggregation and purchase prices.
- Bonus Buy feature selection.
- Final symbol weights and paytable.
- SDK-native book events and RGS bet-mode configuration.

The configuration is a starting model only. Weights and pays must be optimized with the complete mode model. A 96% target is not evidence of achieved RTP. No mode is balanced until reproducible simulations, confidence intervals, hit/feature frequencies, volatility, cap probability and payout accounting are reviewed.

## Accuracy policy
1. Product-locked values are validated in code.
2. Provisional values are versioned configuration.
3. Never copy sample-game RTP, weights, paytable, prices or trigger thresholds.
4. Use deterministic seeds for reproducible simulations.
5. Account separately for base game, free spins, Bonus Buy and each Super Spin.
6. Fail acceptance if any paid mode exceeds its cap or RTP acceptance band.
