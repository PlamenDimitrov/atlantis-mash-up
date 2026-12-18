# Movement

Strictly server authoritative, grid based, 8 directions. The model follows OpenMU's ideas (read for ideas only, no code copied).

## Rules

1. **A position is a whole tile.** A hero is at tile (124,124) or (124,125), never between. One tile is 1 m (100 Unreal units); the tile centre is at `(tileX * 100, tileY * 100)`.
2. **The client never sends a position between tiles.** Every request names whole tiles or whole steps. A tap on the ground is rounded to the nearest tile before anything else happens.
3. **A step goes to one of the 8 neighbour tiles.** No other angles exist. A longer walk is a chain of steps: diagonal first, then straight.
4. **A step is never interrupted.** A new order (other direction, new tap, stick released) takes effect at the next tile.
5. **The server decides.** It checks every step (walkable, speed) and its tile is the truth. The client may start walking at once and is corrected if the server disagrees.
6. **Smoothness is client-only.** Moving between two tile centres, turning, animation and camera lag are visual. They never change the logical tile and are never sent.
7. **Facing is never sent.** It follows from the step direction, or from the attack target.
8. **Height is never sent.** Position is `(tileX, tileY)` only. Each side reads the height from its own copy of the ground. A step is refused if there is no ground, or if it rises or drops more than 0.85 m per metre walked (walls, ledges).

## Network rules (planned: there is no server or protocol yet)

- Send **intent only when it changes**: a tap (start tile plus path or goal tile), a new joystick direction, a stop. Never once per frame and never once per tile.
- For a held joystick, send a short path of the next few tiles and renew it before it runs out.
- A direction fits in 3 bits. A map of 256 x 256 tiles needs 1 byte per axis.
- Other players receive start tile plus steps, batched per server tick, and animate the walk themselves.
- Server tile = client tile + 128 per axis, if maps stay 256 x 256 and the world origin stays at the map centre. To confirm when the server is designed.
- Traffic target: about 10 to 25 bytes per second per moving player per viewer. This is an estimate, not a measurement.

## What is built (client only, Unreal)

| Piece | Where | What it does |
|---|---|---|
| Logical tile | `BP_TopDownCharacter`: `TileX`, `TileY`, `GoalX`, `GoalY`, `bStepping` | The only movement state |
| Order | `GridOrder(X, Y)` | Single entry point for every walk. A server request will be sent from here |
| Step | `StepNext` | One tile toward the goal, then the next. Runs once per tile, no Tick |
| Height | Floor trace in `StepNext` | Puts the hero on the ground of the next tile; refuses walls and ledges |
| Blocked tile | Capsule trace in `StepNext` | Stops on the last free tile. A stand-in for the server walk map |
| Tap / click | `BP_TopDownController.MoveTo` | Rounds to a tile, places the marker on it, orders it |
| Joystick | `GridSteer(Yaw)`, `GridStop` | Snaps to 8 directions; goal is one tile ahead |
| Spawn | `ReceiveBeginPlay` | Puts the hero on a tile centre and turns Unreal's own movement off |

Unreal's `CharacterMovement` and the navmesh are **not** used to move the hero. Do not bring back `SimpleMoveToLocation` or `AddMovementInput`: both leave the hero between tiles.

## Known limits and open points

- **Tile 0 to 255 and a walk map are not built.** Client tiles are centred on the world origin and can be negative.
- **No path finding around walls.** A blocked step stops the walk. Path planning on the walk map comes with that map.
- **One floor per tile.** Two walkable levels on the same x and y (a bridge over a path) need a different answer.
- **The server will need the same ground data** (a height and walk map per tile) to make the same decisions. Not built.
- **The order function is called more often than a server message should be.** A held joystick refreshes the goal every frame, so the network layer must send only changes (see above).
- **Walk speed is one named state, "running": 4.92 tiles per second** (the old 6, made 18% slower on 2026-12-18). Server: `RUNNING_TILES_PER_SECOND` in `World.java`. Client: `RunningSpeed` (492 Unreal units per second) in `BP_TopDownCharacter`. Change both together. The movement research assumed about 3. Diagonal steps take 1.41 times as long, so speed is the same in every direction. OpenMU does it the same way: no separate run state, one speed value times a factor, and a step delay proportional to the step length (read for ideas only).
- **Not measured on a phone or tablet.**

## Server side (built, localhost only)

- The client still walks by itself. The C++ link (`Source/AtlantisMashUp/ServerLink.cpp`) sends a `Move(from tile, goal tile)` only when the goal changes, or when the hero stopped short.
- The server walks the same path (diagonal first) at the running speed (4.92 tiles per second) and sends its tile at most 10 times per second.
- A client may claim to be up to 3 tiles ahead (a budget that refills at walking speed). Beyond that the server keeps its own tile.
- The client is put back when it is more than 4 tiles off, or more than 1 tile off while standing still.
- Other heroes are copies of the hero character that nobody controls (`OtherHeroes.cpp`). They get the reported goal as a walk order and are moved directly only when far off. Bots are heroes without an account (made and removed on the admin page); the server wanders each within 4 tiles of its home, and their positions are not saved. A player hears of at most the 40 nearest heroes.
- **Not built:** the server has no ground or walk map, so it does not know walls. It learns about a wall only when the client stops.

## Compared with OpenMU (read for ideas only)

- OpenMU's client sends the start tile plus up to 16 step directions; we send start and goal and let both sides use the same path rule. Sending steps will be needed once there is path finding around walls.
- OpenMU runs one walking task per character and tells each observer the target and steps.
- For "who is online" it keeps an in-memory list of logged-in accounts and **refuses** a second login. We keep the list in memory too, but the **new login replaces the old** (proposed, can be changed).
