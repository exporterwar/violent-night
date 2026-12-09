# SDK Mapping — VIOLENT NIGHT

Checked: 2026-12-10  
Status vocabulary: **Verified** = supported by official documentation reviewed; **Unresolved** = exact source/API mapping not yet inspected; **Owner decision** = product rule is not approved.

This is a conservative documentation-level mapping. Exact class/function names are intentionally omitted until inspected in a pinned SDK revision.

| VIOLENT NIGHT requirement | Official area / source | Required implementation or test | Status |
|---|---|---|---|
| 7×7 Cluster Pays board | Math SDK `games/0_0_cluster`; `src/calculations/`; `src/state/` | Inspect sample board configuration and cluster evaluator; add 7×7 board invariant tests after exact API inspection. | Owner decision + unresolved |
| Cluster size and adjacency | Math SDK cluster calculation path | Unit tests for connected components, boundaries, simultaneous clusters and tie/overlap handling. | Owner decision |
| Cascades/refills | Math SDK cluster sample and state/event paths | Deterministic tests for evaluation order, symbol refill and termination. | Owner decision + unresolved |
| Symbol inventory, weights and paytable | Math SDK game configuration and simulation setup | Validate symbol definitions, payout table and weighted distribution; statistical report. | Owner decision |
| Wild behavior | Math SDK calculation/win logic | Tests for substitution scope and interactions with other specials. | Owner decision |
| Scatter / Bonus trigger | Math SDK feature/state/event paths | Trigger boundary tests and feature-frequency simulation. | Owner decision |
| Bonus spins and retrigger | Math SDK state/event paths | State-transition tests, spin accounting and retrigger-limit tests. | Owner decision |
| 2× bonus-entry multiplier | Confirmed product parameter; exact multiplier application path not mapped | Tests proving precisely which wins it multiplies and whether it persists/progresses. | Confirmed value; implementation unresolved |
| Bonus Chaser | No approved rule | Define trigger, collection, award and retrigger semantics before mapping. | Owner decision |
| Bonus Buy at 100× base bet | RGS bet modes and Math SDK mode configuration | Verify mode identifier, cost multiplier, awarded feature and independent mode math. | Price confirmed; mode mapping unresolved |
| Super Spin 1 starts at 32× | Product decision record; Math SDK multiplier/event paths | Define cell placement and aggregation; test exact payout behavior. | Starting multiplier confirmed; mechanics unresolved |
| Super Spin 2 starts at 128× | Product decision record; Math SDK multiplier/event paths | Define board coverage and aggregation; test exact payout behavior. | Starting multiplier confirmed; mechanics unresolved |
| Super Spin purchase prices | RGS bet modes / Math SDK mode configuration | Price only after rules and mode RTP/cost simulation. | Owner decision |
| 96% target RTP | Math SDK simulation/analysis and mode configuration | Produce reproducible per-mode and combined RTP reports with clearly stated weighting. | Target confirmed; achieved RTP unverified |
| 50,000× maximum win | Math SDK payout/win-cap logic and mode cost accounting | Test cap boundary and denominator for every paid mode; prove no outcome exceeds cap. | Target confirmed; denominator unresolved |
| Precomputed outcomes and publish files | Math SDK write-data and publish workflow; Engine math file format docs | Run official format checks and validate generated artifacts against current Studio schema. | Architecture verified; exact schema unresolved |
| Frontend event playback | Web SDK and Math SDK event structures | Map exact event schema; verify every math event has a matching renderer/animation. | Unresolved |
| Authentication and wallet session | RGS `/wallet/authenticate` | Integration test with staging session; do not hardcode `rgs_url` or session IDs. | Documentation verified; implementation unresolved |
| Bet placement | RGS `/wallet/play` | Validate selected mode, amount and server response; test rejected bet constraints. | Documentation verified; implementation unresolved |
| Round completion | RGS `round.active`, `/wallet/end-round` | Test zero-payout auto-completion and active winning-round settlement. | Documentation verified; implementation unresolved |
| Multi-step round recovery | RGS `/bet/event` and authenticate response | Disconnect/reload tests at each bonus event boundary. | Documentation verified; implementation unresolved |
| Currency and bet precision | RGS money and bet validation docs | Unit tests for six-decimal integer amount conversion and min/max/step constraints. | Documentation verified; implementation unresolved |

## Source references

- Math SDK overview: https://stake-engine.com/docs/math
- Math SDK setup: https://stake-engine.com/docs/math/setup
- Math SDK quick start: https://stake-engine.com/docs/math/quick-start
- Math SDK directory: https://stake-engine.com/docs/math/sdk-directory
- RGS: https://stake-engine.com/docs/rgs
- Web SDK: https://github.com/engineio/web-sdk
- Math SDK: https://github.com/engineio/math-sdk

## Mapping completion gate

Do not mark a row fully verified until the exact source file, symbol/API, pinned commit SHA and a relevant test are recorded. A documentation statement alone does not verify a concrete SDK class or method.
