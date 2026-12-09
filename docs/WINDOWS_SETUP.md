# Windows 11 Development Setup

This guide records the currently documented tool requirements. It is not a claim that the VIOLENT NIGHT project has been built or tested on Windows.

## 1. Math SDK toolchain

Official Math SDK setup documentation requires:
- Python 3.12 or newer
- pip
- Make for the documented `make setup` workflow
- Rust/Cargo only when using the SDK optimization algorithm

From PowerShell, verify installed versions:

```powershell
py --version
python --version
python -m pip --version
make --version
cargo --version
```

The official setup page documents the Make workflow:

```powershell
make setup
```

The SDK creates an `env/` virtual environment. Its documented Windows activation command is:

```powershell
.\env\Scripts\activate.bat
```

The official test command is:

```powershell
make test
```

The documented per-game run command is:

```powershell
make run GAME=<game_id>
```

Do not run a game-generation command until the project-specific configuration and math decisions have been approved. Generated outputs must be inspected before any publishing action.

## 2. Web SDK toolchain

The inspected official Web SDK root `package.json` declares:
- Node.js `>=22.16.0`
- pnpm `10.5.0`

Verify:

```powershell
node --version
pnpm --version
```

After the VIOLENT NIGHT frontend scaffold is intentionally created, the upstream workspace commands can be adapted to the selected app. The upstream README documents commands such as:

```powershell
pnpm install
pnpm run dev --filter=<MODULE_NAME>
pnpm run build --filter=<MODULE_NAME>
```

Do not assume a VIOLENT NIGHT app/module name until the repository structure is approved.

## 3. Source snapshots used for this guide

- Math SDK: `141b4e89065ac4400769709a919259a923430c4d`
- Web SDK: `1843d60cedb94b390e641b563f32ad64353bec5e`

See [SDK Source Audit](SDK_SOURCE_AUDIT.md) for the exact source paths and caveats.

## 4. Important limitations

- This guide does not install software on the owner's PC.
- No local build, test, simulation or RGS integration has been executed as part of writing this document.
- The SDK source snapshots may change upstream; re-audit and update pins before implementation.
- Do not place credentials, session IDs, wallet data, private keys or real player data in the repository.
