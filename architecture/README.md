# Architecture

Rules for how the game is built. One subfolder per subject. Read the subject before changing it.

**The main constraint behind everything here:** the game is strictly **server authoritative** and optimised for **low network traffic** (mobile first, cheap servers). How the server runs the world (one tick per map, monsters, spawns) is in [server-authoritative/](server-authoritative/MONSTERS_SPAWM_README.md).

| Subject | Document |
|---|---|
| Server authoritative world: tick, monsters, spawns (research and proposal) | [server-authoritative/MONSTERS_SPAWM_README.md](server-authoritative/MONSTERS_SPAWM_README.md) |
| Real-time optimizations: prediction, reconciliation, interpolation, lag compensation (proposal) | [real-time-optimizations/README.md](real-time-optimizations/README.md) |
| Movement | [movement/README.md](movement/README.md) |
| Graphics quality and development guide | [graphics/README.md](graphics/README.md) |
| How heroes are displayed: one complete model per place (skins) | [skins/DISPLAY_READ.me](skins/DISPLAY_READ.me) |
| How the game UI is built (Slate in C++, screens, rules) | [ui/README.md](ui/README.md) |
| Mobs: roster, skeletons, pipeline | [mobs/README.md](mobs/README.md) |
| Skills: data, ranks, range, and automatic offense | [skills/README.md](skills/README.md) |
| Auto Farming: hunt modes, pickup, and recycling | [features/AUTO_FARMING.MD](features/AUTO_FARMING.MD) |
| Accounts, login, heroes and maps | [accounts/README.md](accounts/README.md) |
| Communication (UDP, TCP fallback) | [communication/README.md](communication/README.md) |
| Hosting (one VPS, backups elsewhere) | [hosting/README.md](hosting/README.md) |
| Event-driven gameplay (no per-frame gameplay Tick) | [../unreal-mcp/EVENT_DRIVEN.md](../unreal-mcp/EVENT_DRIVEN.md) |

Each document says what is **built** and what is only **planned**. Keep that split true when you change code.
