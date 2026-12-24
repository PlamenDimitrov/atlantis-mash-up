# Architecture

Rules for how the game is built. Documents are grouped by what they are about; read the document before changing the subject.

**The main constraint behind everything here:** the game is strictly **server authoritative** and optimised for **low network traffic** (mobile first, cheap servers). How the server runs the world (one tick per map, monsters, spawns) is in [game-mechanics/server-authoritative/](game-mechanics/server-authoritative/MONSTERS_SPAWM_README.md).

## Where things are

| Folder | What belongs here | Add a document here when... |
|---|---|---|
| [game-mechanics/](game-mechanics/) | How the game plays: rules, data and numbers a player can feel | it is about heroes, items, monsters, skills, movement, how the world is shown, or the player's screens |
| [server/](server/) | The server side that is not a game rule: accounts and the network | it is about logins, accounts, connections or messages |
| [optimizations/](optimizations/) | Making it cheap and smooth on a phone and on the wire | it is about model and effect limits, LODs, or lag handling |
| [optimizations-v2/](optimizations-v2/README.md) | One numbered plan for more players: measuring, database batches, TCP only with joined messages, grouped hits, network speed modes, gates (map copies), hosting costs (tasks open) | it changes this plan; other optimizations go in `optimizations/` |
| [events-log/](events-log/README.md) | The event log written by the server (balance data, cheat detection) | it is about what the server records |
| [features/](features/AUTO_FARMING.MD) | Whole player features that cut across the groups above | it is one feature with its own modes (auto farming) |
| [end-to-end-hd-modeling/](end-to-end-hd-modeling/README.md) | From one HD master Blender project per hero to the game models (proposal, tasks open) | it is about how hero models are made, from source to import |
| [hosting/](hosting/README.md) | Where and how the server runs, backups | it is about servers, costs, deployment |
| [blueprint/](blueprint/blueprint.md) | The high level game idea (vision, early draft) | it is the "why" and not the "how" |

A new group is fine when five or more documents share a subject; say it in this table.

## game-mechanics/

| Subject | Document |
|---|---|
| Server authoritative world: tick, monsters, spawns (research and proposal) | [server-authoritative/MONSTERS_SPAWM_README.md](game-mechanics/server-authoritative/MONSTERS_SPAWM_README.md) |
| Movement: tiles, walk maps, prediction rules | [movement/README.md](game-mechanics/movement/README.md) |
| Items, gear grades, hero stats | [items/README.md](game-mechanics/items/README.md) |
| Hero stats: what strength, agility and energy give, agility needed by items (plan, tasks open) | [hero-stats/README.md](game-mechanics/hero-stats/README.md) |
| Damage types: physical and magic, Double, Fatal, Poison, Pure, and their colours | [damage-types/README.md](game-mechanics/damage-types/README.md) |
| Gear upgrades: +N levels, Weapon and Armor Upgrade Stones from salvaged rares, free transfer | [upgrade-gear/README.md](game-mechanics/upgrade-gear/README.md) |
| Player Power rating: one strength number, the leaderboard (built), recommendations and PvP matching (open) | [player-power-rating/README.md](game-mechanics/player-power-rating/README.md) |
| Skills: data, ranks, range, and automatic offense | [skills/README.md](game-mechanics/skills/README.md) |
| Balancing the heroes: a simulated run through the quest line (plan, tasks open) | [balance/README.md](game-mechanics/balance/README.md) |
| Leveling in phase 1: pace to level 700, daily maximum, Plus (plan, tasks open) | [leveling/README.md](game-mechanics/leveling/README.md) |
| Bosses: 40 seconds, revive and return (plan, tasks open) | [bosses/README.md](game-mechanics/bosses/README.md) |
| Arena EXP: private runs for 1 to 3 heroes, waves, bosses, shared experience | [arena/README.md](game-mechanics/arena/README.md) |
| Mobs: roster, skeletons, pipeline | [mobs/README.md](game-mechanics/mobs/README.md) |
| How heroes are displayed: one complete model per place (skins) | [skins/DISPLAY_READ.me](game-mechanics/skins/DISPLAY_READ.me) |
| How the game UI is built (Slate in C++, screens, hero picture in the bag, rules) | [eventdriven-ui/README.md](game-mechanics/eventdriven-ui/README.md) |
| Login, server access and Android | [login/README.md](game-mechanics/login/README.md) |

## server/

| Subject | Document |
|---|---|
| Accounts, login, heroes and maps | [accounts/README.md](server/accounts/README.md) |
| Communication (TCP only is decided, UDP will be removed) | [communication/README.md](server/communication/README.md) |

## optimizations/

| Subject | Document |
|---|---|
| Graphics quality and development guide: model limits for every hero, LODs, shadows, effects | [graphics/README.md](optimizations/graphics/README.md) |
| Hand-made LODs: how the three LODs of a gear piece are made | [graphics/hand-made-lods.md](optimizations/graphics/hand-made-lods.md) |
| Real-time optimizations: prediction, reconciliation, interpolation, lag compensation (proposal) | [real-time-optimizations/README.md](optimizations/real-time-optimizations/README.md) |
| AFK safe mode: fewer updates for heroes on Auto, full speed for active players (idea) | [afk-safe-mode/README.md](optimizations/afk-safe-mode/README.md) |

## Other

| Subject | Document |
|---|---|
| Event log: balance data and cheat detection | [events-log/README.md](events-log/README.md) |
| Auto Farming: hunt modes, pickup, and recycling | [features/AUTO_FARMING.MD](features/AUTO_FARMING.MD) |
| Hosting (one VPS, backups elsewhere) | [hosting/README.md](hosting/README.md) |
| Game idea blueprint (high level, draft) | [blueprint/blueprint.md](blueprint/blueprint.md) |
| Story: The Broken Clock, cities, ages and gear themes | [blueprint/story.md](blueprint/story.md) |
| Event-driven gameplay (no per-frame gameplay Tick) | [../unreal-mcp/EVENT_DRIVEN.md](../unreal-mcp/EVENT_DRIVEN.md) |

Each document says what is **built** and what is only **planned**. Keep that split true when you change code.
