# VIOLENT NIGHT — Cluster Evaluation Model

Status: provisional V1 implementation. This is not a final game-math approval.

## Implemented

- Board dimensions are checked against the configured 7×7 rules.
- Paying symbols are evaluated in the order declared in the rules.
- Components use orthogonal adjacency only.
- A Wild substitutes for the paying symbol being evaluated.
- Scatter and Chaser are excluded from paying clusters.
- Cluster size selects the highest configured paytable tier not exceeding it.
- Evaluation is deterministic and has no random-number dependency.
- Unknown symbols and invalid board dimensions fail fast.

## Provisional Wild interpretation

For each paying symbol, connected cells containing that symbol or Wild are
evaluated as a component. A Wild may be included in more than one paying
symbol's component if the board geometry allows it. A Wild-only component
does not pay. This interpretation is configurable only by changing the
evaluator and must be confirmed before release.

## Not implemented here

This module does not remove winning cells, refill the board, perform cascades,
evaluate scatter triggers, update bonus state, apply Super Spin multipliers,
settle a wager, or enforce the round max-win cap. Those are separate stages.
The current paytable and symbol weights remain uncalibrated. No RTP claim is
made by this module.
