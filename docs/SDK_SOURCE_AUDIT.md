# SDK Source Audit — VIOLENT NIGHT

Checked: 2026-12-10  
Scope: official Stake Engine documentation and public SDK repository landing/documentation pages. This is a documentation-level audit, not a source-code execution audit.

## 1. Primary sources reviewed

| Area | Official source | What it establishes |
|---|---|---|
| Engine overview and publishing model | https://stake-engine.com/docs | Engine games publish static math outcomes and a browser frontend; math and frontend SDKs are optional if the published formats are met. |
| Math SDK overview | https://stake-engine.com/docs/math | Python-based framework for defining rules, simulating outcomes and optimizing payout distributions. |
| Math SDK setup | https://stake-engine.com/docs/math/setup | Python 3.12+ and pip required; Rust/Cargo required when using the optimization algorithm; Windows activation command is documented. |
| Math SDK quick start | https://stake-engine.com/docs/math/quick-start | Sample games are under `games/`; run configuration is handled by each game's `run.py`; generated publishing files are under `library/publish_files/`. |
| Math SDK directory | https://stake-engine.com/docs/math/sdk-directory | Documents `games/`, `src/`, `utils/`, `tests/`, `docs/` and optimization directories; identifies `0_0_cluster` as a cascading cluster-wins sample and `template` as a starting template. |
| Math SDK repository | https://github.com/engineio/math-sdk | Official public repository; README describes a Python-based engine. |
| Web SDK repository | https://github.com/engineio/web-sdk | Official public repository; README describes Svelte 5, PixiJS 8 and TurboRepo, and gives Node 22.16.0 / pnpm 10.5.0 setup instructions. |
| RGS | https://stake-engine.com/docs/rgs | Authenticate/play/end-round lifecycle, launch parameters, money units, bet validation and bet-mode cost multipliers. |

## 2. Verified publishing and math architecture

The Engine documentation states that a published game contains two static-file components:

1. Math outcomes generated before publication, with outcome records and payout/selection data.
2. A frontend that renders the selected outcome events.

The RGS selects an outcome according to the published selection weights and returns events through the wallet play response. This supports the repository rule that the browser must render authoritative results rather than determine payouts itself.

The Math SDK documentation describes the math engine as generating game logic, lookup tables, compressed game files and simulation outputs. The SDK is optional: a custom math or frontend implementation is possible if the files satisfy the formats accepted by Studio.

## 3. Verified SDK and environment facts

### Math SDK
- Python 3.12 or newer is required by the current setup documentation.
- pip is required.
- Rust/Cargo is required if the optimization algorithm is used; it is not stated as a universal requirement for every math build.
- The documented Make-based setup creates an `env/` virtual environment and installs requirements.
- The Windows activation example is `env\\Scripts\\activate.bat`.
- Per-game simulation configuration is in that game's `run.py`; the quick-start example uses `make run GAME=0_0_lines`.
- The documented publishing output location is `library/publish_files/`.

### Web SDK
The official repository README currently describes:
- Svelte 5
- PixiJS 8
- TurboRepo
- Node.js 22.16.0
- pnpm 10.5.0

The README demonstrates building the `lines` app with `pnpm run build --filter=lines`. This is an example command, not yet a VIOLENT NIGHT build command.

## 4. RGS lifecycle facts relevant to this game

The RGS documentation describes:
- `/wallet/authenticate` must be called before wallet play/balance/end-round operations.
- `/wallet/play` starts a betting round.
- A non-zero win round remains active and must be completed with `/wallet/end-round`.
- A zero-payout round may be closed by `/wallet/play` itself; the frontend must inspect `round.active`, not assume it.
- A player can have only one active round.
- `/bet/event` can record progress through multi-step rounds; an unfinished round can be restored after reconnect through authentication data.
- The `rgs_url` launch parameter must not be hardcoded.
- RGS monetary amounts are integer values with six decimal places of precision.
- Bet amount must satisfy authenticated `minBet`, `maxBet` and `stepBet` constraints.
- Bet modes expose a `costMultiplier`; player debit is base bet multiplied by the selected mode cost multiplier.

These are integration constraints, not permission to assume VIOLENT NIGHT's mode identifiers or cost multipliers.

## 5. Important project implications

1. VIOLENT NIGHT's 7×7 board and feature events must be represented in the authoritative math/event pipeline.
2. Cluster, cascade, bonus and Super Spin rules must be finalized before a valid outcome model can be implemented.
3. Each paid mode must be mapped to its actual RGS mode configuration and cost multiplier. Do not assume a displayed feature multiplier is also a purchase price.
4. The 50,000× cap requires an explicit definition of its denominator (base bet or total mode debit) before math can be validated.
5. Reconnect/resume behavior matters for any multi-step bonus or feature sequence.

## 6. Not yet verified at source-code level

The following remain open and must not be described as verified:
- Exact current Math SDK commit SHA/tag to pin.
- Exact current Web SDK commit SHA/tag to pin.
- Exact template files and current cluster sample implementation details.
- Exact Python class/function/event field mapping for this game's intended mechanics.
- Exact Web SDK event playback API and authentication integration points for the pinned revision.
- Exact publication schema details and format-check behavior for the pinned revision.
- Whether the SDK has changed since the documentation pages were last updated.

## 7. Next audit steps

1. Fetch both repositories' current default-branch commit SHAs and record them.
2. Inspect the Math SDK `games/template` and `games/0_0_cluster` source files at the pinned commit.
3. Inspect the Web SDK `apps/lines` starter and event playback flow at its pinned commit.
4. Map exact source symbols and tests in `SDK_MAPPING.md`.
5. Re-run this audit whenever either pinned SDK revision changes.

## Source links

- https://stake-engine.com/docs
- https://stake-engine.com/docs/math
- https://stake-engine.com/docs/math/setup
- https://stake-engine.com/docs/math/quick-start
- https://stake-engine.com/docs/math/sdk-directory
- https://stake-engine.com/docs/rgs
- https://github.com/engineio/math-sdk
- https://github.com/engineio/web-sdk
