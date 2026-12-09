# VIOLENT NIGHT Release and Publishing Checklist

This is a gate checklist, not evidence that any item has passed.

## Product specification
- [ ] Symbol inventory and complete paytable approved.
- [ ] Cluster minimum, adjacency and Wild substitution approved.
- [ ] Cascade/refill/evaluation order approved.
- [ ] Scatter, Bonus, Super Bonus and retrigger rules approved.
- [ ] Bonus Chaser rules approved or explicitly removed.
- [ ] Bonus Buy award and cost confirmed.
- [ ] Super Spin 1 and 2 mechanics, multipliers and prices confirmed.
- [ ] Per-mode cost, RTP target and max-win denominator approved.

## Math
- [ ] Exact Math SDK revision pinned and source map updated.
- [ ] Deterministic tests cover every calculation and state transition.
- [ ] Simulations run for every paid mode.
- [ ] RTP and volatility reports reviewed.
- [ ] Hit frequency and feature frequency measured.
- [ ] Max-win probability and 50,000x cap tested on the approved denominator.
- [ ] Cross-mode RTP and cost accounting checked.
- [ ] Official RGS format checks pass.
- [ ] Generated files are reproducible and match the recorded configuration.

## Frontend
- [ ] Exact Web SDK revision pinned.
- [ ] Every emitted book event has a matching frontend handler.
- [ ] UI values match server/RGS book events.
- [ ] No client-side outcome generation or authoritative payout calculation.
- [ ] Responsive layouts and supported devices tested.
- [ ] Sound, animation, loading, errors and reconnect behavior tested.
- [ ] Bonus and Super Spin flows tested against actual event sequences.

## RGS and operational QA
- [ ] Authentication and launch configuration tested.
- [ ] Min/max/step bet validation tested.
- [ ] Every bet mode maps to its approved cost multiplier.
- [ ] Zero-win and non-zero-win round completion tested.
- [ ] Active-round recovery and reconnect tested.
- [ ] Currency precision and payout conversion tested.
- [ ] Limits, replay and error paths tested.
- [ ] No credentials or sensitive data committed.

## Publishing
- [ ] Studio file format and reviewer requirements rechecked.
- [ ] Final math version and frontend build hashes recorded.
- [ ] Required compliance/approval evidence collected.
- [ ] Final owner sign-off recorded.
- [ ] Rollback/version plan documented.
