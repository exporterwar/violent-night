# Contributing to VIOLENT NIGHT

## Before changing code
1. Read `AGENTS.md`, `README.md`, and the current documents in `docs/`.
2. Check the pinned SDK source snapshots in `docs/SDK_SOURCE_AUDIT.md`.
3. Keep product decisions, technical facts, proposals and assumptions clearly separated.
4. Do not copy sample-game payout math, paytables, symbol weights, feature prices or outcome distributions.

## Change discipline
- Use focused branches and descriptive commits.
- Keep secrets, wallet credentials, session IDs and local environment files out of Git.
- Add tests for every new deterministic rule.
- Record exact commands and their real results. Never report an unrun test as passed.
- Update the relevant documentation whenever a confirmed game rule or SDK contract changes.

## Pull requests
Every pull request should state:
- What changed and why.
- Which confirmed requirement it implements.
- SDK revision(s) used.
- Tests/checks run and their results.
- Remaining risks and owner decisions.

## Math and game integrity
The frontend renders authoritative book events. It must not generate outcomes or calculate authoritative payouts. Do not claim an RTP, volatility, max-win probability, certification or production readiness without reproducible math output and the required review evidence.
