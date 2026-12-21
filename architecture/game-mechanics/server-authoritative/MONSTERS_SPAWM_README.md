# Monsters and spawns on a server-authoritative server

**Status: research and a proposal. A first version is built (2026-12-19): spawns, respawn queue, simple AI, combat; see `architecture/game-mechanics/mobs/README.md`. Not yet built from this proposal: the 8 x 8 hot cells, `MobPath` and `MobAttack` messages (the server sends `MobActor` and `Damage` instead), flow fields.** Written 2026-12-19.

What we looked at: how OpenMU and MU Immortal handle monsters, spawns and the server tick, and how Path of Exile keeps players and server in step. Then a proposal for our own server, which aims for low latency and low traffic.

Sources in the repo:

- OpenMU server: `arpg-design-workbench/real game code/OpenMU server/`
- MU Immortal client Lua: `arpg-design-workbench/real game code/MU Immortal client lua/`
- Our server: `server/backend/src/main/java/com/atlantismashup/server/game/World.java`

## 1. OpenMU

**There is no world tick.** Every monster has its own timer, and so does every other repeating job (item removal, buffs, the 1-second periodic tasks in `GameContext`).

### Spawns

File: `src/GameLogic/MapInitializer.cs`

- A map definition holds a list of `MonsterSpawnArea` entries. Each entry has a monster type, a rectangle, a `Quantity` and a `SpawnTrigger`.
- The spawn triggers are:
  - `Automatic`: spawned when the map is made, and respawns.
  - `Wandering`
  - `OnceAtEventStart` and `AutomaticDuringEvent`
  - `OnceAtWaveStart` and `AutomaticDuringWave`, used by mini-games.
- When a map is made, the server creates `Quantity` monsters for every area. The objects live for as long as the map.
- **Respawn** (`src/GameLogic/NPC/AttackableNpcBase.cs`, `OnDeathAsync`): when a monster dies, the server starts `Task.Run(Task.Delay(RespawnDelay))` and puts the same object back on the map afterwards. A spawn area can override the monster's respawn delay with its own.

### AI

File: `src/GameLogic/NPC/BasicMonsterIntelligence.cs`

- Each monster has one `System.Threading.Timer`. It fires every `AttackDelay` (often 1 to 2 seconds) and starts 0 to 100 ms late at random, so that monsters don't all think at the same moment.
- Each time it fires, the monster does one thing:
  1. If it is dead, stunned, asleep or already walking: nothing.
  2. If its target is in attack range and in sight: attack.
  3. If its target is in view: walk to a random tile near the target.
  4. If it has no target: a random wander step.
- Choosing a target: the nearest attackable player in the monster's observer list, preferring one in line of sight.
- **Sleeping monsters:** the AI timer starts at `OnFirstObserverAdded` and is disposed at `OnLastObserverRemoved` (`src/GameLogic/NPC/Monster.cs`). A monster that no player sees costs nothing. This is the most useful idea in OpenMU.

### Movement and view

- `src/GameLogic/Walker.cs` walks a path of up to 16 steps, with a delay per step of `MoveDelay` × tile distance.
- `src/GameLogic/BucketAreaOfInterestManager.cs` splits the 256 × 256 tile map into buckets. A player watches the buckets within `InfoRange`, which is 12 tiles by default.
- The walk packet (`src/GameServer/RemoteView/World/ObjectMovedPlugIn.cs`) sends **the whole path once**: the target X and Y, then up to 16 directions packed into 4 bits each. Positions are not streamed.

### Weak points for us

- Thousands of timers share the .NET thread pool, and every AI tick takes an async reader lock on the observer list.
- Monsters act in no fixed order, so packets can't be collected and sent once per tick, and bugs can't be replayed.
- A monster can only react once per `AttackDelay`, so it responds slowly.

## 2. MU Immortal (client Lua only, no server code)

- The client connects over TCP only, with a heartbeat every 15 seconds (`luacore/net/netmanager.lua`).
- View messages come in families (`gamecontroller/serverviewcontroller.lua`):
  - `ResMonsterEnterView` sends the full description of a monster once, when it comes into view.
  - `ResUpdateRoundMonster` sends changes.
  - `ResExitView` tells the client the monster left view.
  - `ResBuildView` and `ResUpdateView` build or refresh the whole view.
- `ResMove` (message 100201) carries `lid, x, y, action (stand / walk / run), moveSpeed`. It is sent on each tile change, and the client moves the model there smoothly. `ServerViewFixer` handles moves for units the client doesn't know yet.
- It is the same server-authoritative idea as OpenMU, but it sends more often than OpenMU's whole-path packet.

## 3. Path of Exile (short)

- **The server is authoritative.** GGG's staff post says that every calculation that affects a player's progress is done on their servers.
- **Predictive mode** (the original model):
  - The client plays the player's own action immediately.
  - The server works out the hit before the swing lands and sends a tentative result, so it arrives in time.
  - The problem: **each client pathfinds nearby monsters itself**, toward where *it* thinks the player is. The paths drift apart, which causes desync, rubber-banding and the `/oos` resync command.
- **Lockstep mode** (added 2014):
  - The client waits for the server, so it never desyncs, but every action is delayed by the player's ping.
  - "Auto" switches between the two modes at about 150 ms ping.
  - Players report that PoE 2 behaves as lockstep only.
- No official figures on tick rate or bandwidth were found.

**Lesson: never let the client run monster AI. Predict only the player's own hero.**

Sources:

- [GGG: Client-server Action Synchronisation](https://pathofexile.com/forum/view-thread/889669)
- [PoE wiki: Networking mode](https://poewiki.net/wiki/Desync). Only the search summary was available; the page itself blocked the fetch.
- [PoE 2 forum: network freezes and lockstep](https://www.pathofexile.com/forum/view-thread/3887145)
- [PC Gamer: The making of Path of Exile](https://pcgamer.com/the-making-of-path-of-exile)

## 4. Proposal for our server

`World.java` already runs one loop at 20 Hz (`TICK_MS = 50`). Keep that, and don't copy OpenMU's timer per monster.

1. **One single-threaded tick per map.** No locks, a fixed order, and runs that can be replayed. A map with no players steps at 1 Hz or stops.
2. **Only hot cells run.** Split the map into 8 × 8 tile cells. A cell is hot when a player is within view range plus a margin. Only monsters in hot cells run AI. This is OpenMU's "no observer, no AI" idea, but checked per cell, which is cheaper.
3. **Monsters think less often than they move.** AI decides at about 5 Hz, spread out by `id % 4` so that a quarter of the monsters think on each tick. Walking advances every tick. Attack and skill cooldowns are counted in ticks.
4. **Respawns use one timer queue**: a priority queue or timer wheel, ordered by the tick number when the monster comes back. No task per dead monster.
5. **Spawn areas work like OpenMU's**: monster type, rectangle, quantity, trigger and respawn delay. They are kept as admin and database data, not in code.
6. **Send intentions, not positions.** Every message carries the tick number it applies to.
   - `MobPath(id, startTick, from, to, gait)` is about 10 bytes and is sent only when the plan changes. The client plays the path from `startTick` and can skip ahead by the delay it knows about. The client runs no monster AI, so the PoE desync cannot happen.
   - `MobAttack(id, target, skill, hitTick)` is sent when the swing starts. The server decides the result at that moment and sends it in the same message, so the damage number appears exactly when the swing lands. This is PoE's tentative-result trick, but it is safe here because the server has already decided.
   - When a monster enters view, the client gets its full state once. When it leaves view, the client gets a short message, or forgets it after a timeout.
7. **One datagram per viewer per tick.** Collect everything a viewer needs to see that tick, put the nearest things first, and keep it under the 1,200-byte rule in `architecture/server/communication/`.
8. **Only the player's own hero is predicted.** Movement already works this way; do the same for the attack animation. For monsters, the server is always right.
9. **Pathfinding on the walk map:**
   - Paths are short, up to 16 steps, as in OpenMU.
   - A chasing monster plans a new path only when its target has moved more than 2 tiles.
   - When many monsters chase one player, one flow field from that player is cheaper than one A* search per monster.

### Fix first

`tellAboutOthers` in `World.java` checks every viewer against every body each time it sends. That's fine for 40 heroes, but not with hundreds of monsters. Build the 8 × 8 cell grid from point 2 before adding monsters.

### Rough traffic (estimate, not measured)

With 30 monsters in view, each changing its path every 2 to 3 seconds, plus attacks: about 200 to 400 bytes per second per player. Streaming positions at 10 Hz would cost far more.

## Open points

- What gets measured in the load test: tick time with N monsters in hot cells, and bytes per player per second.
- Whether monster definitions and spawn areas live in PostgreSQL (edited on the admin page) or in a DataTable exported from Unreal.
- Before building: move the message formats from section 4 into `architecture/server/communication/`.
