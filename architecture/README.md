# Architecture

Rules for how the game is built. One subfolder per subject. Read the subject before changing it.

**The main constraint behind everything here:** the game is strictly **server authoritative** and optimised for **low network traffic** (mobile first, cheap servers).

| Subject | Document |
|---|---|
| Movement | [movement/README.md](movement/README.md) |
| Graphics quality and development guide | [graphics/README.md](graphics/README.md) |
| Accounts, login, heroes and maps | [accounts/README.md](accounts/README.md) |
| Communication (UDP, TCP fallback) | [communication/README.md](communication/README.md) |
| Hosting (one VPS, backups elsewhere) | [hosting/README.md](hosting/README.md) |
| Event-driven gameplay (no per-frame gameplay Tick) | [../unreal-mcp/EVENT_DRIVEN.md](../unreal-mcp/EVENT_DRIVEN.md) |

Each document says what is **built** and what is only **planned**. Keep that split true when you change code.
