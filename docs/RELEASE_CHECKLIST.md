# VIOLENT NIGHT Release and Publishing Checklist

This is a gate checklist, not evidence that any item has passed.

## Product specification
- [x] Owner-approved V1 gameplay ruleset recorded.
- [x] V1 symbol inventory recorded: A, K, Q, J, MASK, RAVEN, SKULL (paying) and SCATTER (feature); WILD removed, no substitution.
- [x] Cascade/refill/evaluation order recorded.
- [x] Natural Bonus, Regular Bonus Buy, Super Free Spins and retrigger rules recorded.
- [x] Bonus Chaser explicitly deferred to V2 and excluded from V1.
- [ ] Complete seven-symbol paytable approved and calibrated; SKULL highest-paying, numeric tiers still pending.
- [ ] Symbol weights and reel distributions calibrated; legacy WILD-era BR0/FR0 strips must be rebuilt.
- [x] Regular Bonus Buy award/cost (50× → 10 FS) recorded.
- [x] Super Free Spins award/cost (100× → 10 FS) recorded.
- [ ] Legacy Super Spin 1/2 diagnostic helpers explicitly excluded from current SDK paid modes in all math/simulation reports.

## Math
- [x] Exact Math SDK revision pinned and source map updated.
- [ ] Deterministic tests cover every calculation and state transition.
- [ ] Complete diagnostic simulations run for every approved paid mode.
- [ ] RTP and volatility reports reviewed.
- [ ] Hit frequency and feature frequency measured.
- [ ] Max-win behavior and 50,000× cap verified on the approved denominator.
- [ ] Cross-mode RTP and cost accounting checked.
- [ ] Official RGS format checks pass.
- [ ] Generated files are reproducible and match the recorded configuration.

## Frontend
- [x] Exact Web SDK revision pinned.
- [ ] Every emitted book event has a matching frontend handler.
- [ ] UI values match server/RGS book events.
- [ ] No client-side outcome generation or authoritative payout calculation.
- [ ] Responsive layouts and supported devices tested.
- [ ] Sound, animation, loading, errors and reconnect behavior tested.
- [ ] Bonus and Super Free Spins flows tested against actual generated event sequences.

## RGS and operational QA
- [ ] Authentication and launch configuration tested.
- [ ] Min/max/step bet validation tested.
- [ ] Every approved bet mode maps to its approved cost multiplier.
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
