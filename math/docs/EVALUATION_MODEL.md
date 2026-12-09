# VIOLENT NIGHT — Cluster Evaluation Model

Status: Python diagnostic implementation updated on `feat/approved-rules-reconciliation`; CI validation pending.

## Approved evaluation rules

- Board dimensions: 7×7.
- Paying symbols: A, K, Q, J, MASK, RAVEN.
- WILD substitutes for any paying symbol, never Scatter.
- A Wild position can contribute to at most one winning cluster per board evaluation; deterministic assignment follows configured paying-symbol order.
- Scatter does not participate in cluster payouts.
- Minimum cluster size is 5; orthogonal adjacency only.
- All winning clusters are evaluated on the same board and removed simultaneously during cascade resolution.
- Cluster size selects the highest configured paytable tier not exceeding it.

The paytable and weights remain provisional. This module does not certify RTP or Stake Engine compatibility. See `../../docs/OWNER_APPROVED_RULESET.md`.
