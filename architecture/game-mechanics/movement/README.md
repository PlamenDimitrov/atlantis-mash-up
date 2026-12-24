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

- **Walk maps exist for LandCity, WaterCity1 and WaterCity2 (map ids 1, 2 and 4).** See "Walk maps and zones" below. The other maps have none: every tile is walkable. Client tiles are centred on the world origin and can be negative (client tile = server tile - 128).
- **No path finding around walls.** A blocked step stops the walk. Path planning on the walk map comes with that map.
- **One floor per tile.** Two walkable levels on the same x and y (a bridge over a path) need a different answer.
- **The server has no heights**, only the walk map where there is one. Height per tile is not built.
- **The order function is called more often than a server message should be.** A held joystick refreshes the goal every frame, so the network layer must send only changes (see above).
- **Two gaits (message version 3): running 4.92 tiles per second, walking half of it (2.46).** The player chooses on the debug menu's Environment tab; the choice is the `gait` byte of every `Move` (0 running, 1 walking) and the server walks that hero at that speed. Other players' heroes are shown at the speed in the `gait` byte of `Actor`. The hero Blueprint steps at `MoveSpeed`, which the game sets to `RunningSpeed` or half of it. The animation Blueprints switch Idle, Walk and Run (and the aiming versions) by speed: walking below 370 units per second, running above. Bots always run. The old "one speed" note: **running is 4.92 tiles per second** (the old 6, made 18% slower on 2026-12-18). Server: `RUNNING_TILES_PER_SECOND` in `World.java`. Client: `RunningSpeed` (492 Unreal units per second) in `BP_TopDownCharacter`. Change both together. The movement research assumed about 3. Diagonal steps take 1.41 times as long, so speed is the same in every direction. OpenMU does it the same way: no separate run state, one speed value times a factor, and a step delay proportional to the step length (read for ideas only).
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

## Walk maps and zones (WaterCity, message version 4)

- A walk map is 256 x 256 bytes per map, one byte per server tile (row y * 256 + x, y up, so y 0 is the south edge of the picture): bit 1 = safe zone, bit 4 = not walkable. Files: `game/maps/<map>/walkmap.bin`, with `walkmap_preview.png` to look at. They are made from each map's "high level idea" picture by `game/unreal_export/build_walkmap.py` (colour reading plus hand-placed links, the city dome and its wall). **A rough base to refine, not an exact trace.** Run the script again after changing it, and check the preview.
- The server loads them (`WalkMaps.java`, folder `game.maps-dir`, default `../../game/maps`). A step onto a blocked tile is refused and the hero stops where it is. A hero saved on a blocked tile (an old position) is put on the map's spawn tile: WaterCity1 (43,46), the fountain of Poseidonia; WaterCity2 (20,17), the warp.
- **Safe zones: heroes only walk. Outside them, on an underwater map, heroes swim**: running speed with a swimming animation. The server decides the gait from the tile, every tick (`WalkMaps.gait`). `State` (the player's own hero) and `Actor` (everyone else) carry it: 0 running, 1 walking, 2 swimming. The client takes its speed and animation from it. On maps without zones the player still chooses running or walking on the debug menu.
- The safe zone is also the place where combat will be switched off. Not built yet.
- Swimming animation: `AN_Swim` and `AN_SwimIdle` (built by `game/unreal_export/build_swim.py`), played by `ABP_HeroSwim`. The client swaps a hero's animation Blueprint for it while the gait is 2 (`HeroGear.cpp`, `SetSwimming`) and back afterwards. Aiming is forgotten after a swim.
- The Unreal level of WaterCity1 must be built to this grid: tile (x, y) is world (x - 128, y - 128) metres, x to the east and y to the north of the picture. The old level `L_UnderwaterCity` (a bubble around tile 128) does not match and has to be rebuilt.

### WaterCity1 level (L_WaterCity1)

- Built by `game/unreal_export/build_waterterrain.py` (ground mesh from `walkmap.bin`: flat tops on walkable tiles, 12 m cliffs on every blocked edge, the city wall raised 3 m, seabed below), `import_waterterrain.py` and `build_level_watercity1.py`. Re-run them after the walk map changes; do not hand-edit the level ground.
- Tile (x, y) is centred on world ((x - 128) * 100, (y - 128) * 100) cm. The ground collision is the same edges as the server's blocked tiles, so heroes cannot walk where the server would refuse.
- Houses, stalls, lamps and townsfolk come from the old level (`city_layout_old.json`), moved around tile (44, 43) and stretched 1.25 in x; `build_walkmap.py` blocks their footprints (`city_layout.json`).
- The old round level `L_UnderwaterCity` is kept as a backup and no longer used.
- Not play-tested yet. The picture's north/east orientation against Unreal's handedness is not settled.

### LandCity level (L_LandCity, map id 1, built 2026-12-19)

- Walk map: `build_walkmap.py landcity`. The regions (Steppes, Cyclopean plateau, Titan Peaks, Volcano, Harpy Cliffs, Dryad Woodlands, Labyrinth, the green round the city) are polygons drawn in the picture's pixels, the river and the lava are lines, the bridges are short crossings, the octagon wall of Land City has four gates and everything inside is the safe zone. Bit 8 marks low ground (river, lava). **A rough base to refine**, same as WaterCity: check `walkmap_preview.png`.
- Ground: `build_landground_data.py` (cleaned picture as texture, heights, trees) then `build_landterrain.py` in Blender (a smooth ground that climbs from the flat city to 5 m at the volcano, 4 m at Titan Peaks, 3.5 m at the Cyclopean plateau, 2.5 m at the Harpy Cliffs, steepest slope 0.24 m per m; mountains 3 to 9 m above it in 2 m steps, river and lava 2.5 m down, wall 3 m; about 43,000 triangles; heights are client only, the server still has none), `import_landterrain.py`, `build_level_landcity.py` (houses and stalls from `city_layout.json`, fountain, warp pillar, 180 or so trees without collision, clouds and a smoke plume at the volcano, sun, sky). Re-run them after the walk map changes.
- Spawn tile: see "Land City layout and portals". The water city warp pillar stands at (143, 100): it is only a picture, the warp is not built.
- Welcome fountain on the plaza (2026-12-23): model `blender/props/welcome-fountain/`, `import_welcome_fountain.py`, `place_welcome_fountain.py`. It stands on flat ground; the walk map blocks its tiles (203-210, 55-62). The ball turns, the jets flow by the material.
- The old level is kept as `L_LandCity_Old`.

## The client's copy of the walk map

- `Content/WalkMaps/<level>.bin` (written by `build_walkmap.py`, staged for packaging), read by `WalkMap.cpp`.
- `BP_TopDownCharacter`: `GridOrder` ignores a blocked tile, `StepNext` refuses a blocked step.
- Sharing tiles: a hero and a monster may stand on one tile; two heroes only in a safe zone (`World.heroOn`, and the client's `IsStepBlocked` for the player's own hero), two monsters never (`World.mobOn`). Monsters never block a hero.
- `game/maps/landcity/sunken.txt` (from `trace_sunken.py`): tiles open on the picture whose built ground has sunk; `build_walkmap.py` blocks them.
- The same step rule on both sides (`WalkMaps.step`): no diagonal step past a blocked corner. The server stays the one that decides.
- A step is `GridMoveLibrary.StepTo` (`GridMove.cpp`), not `MoveComponentTo`: it hands the rest of a frame to the next step, so the walk does not slow down at every tile. A step keeps the speed it began with, so a stunned or held hero is never given a lower speed: its step waits (`MobSpells::Held`) and goes on afterwards.
- The step's capsule trace is on Visibility, so monsters answer the cursor on Camera only: they never block walking.


## Land City layout and portals

- The city (safe zone) is in the south-east corner of LandCity, with gates north and west; spawn tile (209, 54), next to the welcome fountain, where the camera sees most of it (`WalkMaps.java`; the admin page gives new heroes the same tile). `build_walkmap.py` moves the city geometry there (`CITY_DX`, `CITY_DY`).
- Portals: `World.PORTALS` (server, decides) and `PORTALS` in `build_level_landcity.py` (draws the circles) must name the same tiles. City (199, 47) <-> Cyclopean plateau (78, 170). City (221, 47) -> camp of The Under-Labyrinth (`add_labyrinth_portal.py`); back from its camp (237, 237) and from Talos' hall (25, 13). No level limit.
- Rebuild order after a layout change: delete `sunken.txt`, `build_walkmap.py landcity`, `build_landground_data.py`, `build_landterrain.py` (Blender), `import_landterrain.py`, `build_level_landcity.py`, `trace_sunken.py`, `build_walkmap.py landcity` again.

- The minimap route finding (`MiniMap.cpp`, `CanStep`) asks the walk map too, so it never plans over a tile the hero would refuse.

## Painted maps

The big and small map show a painted picture of the level (`/Game/UI/Maps/T_Map_<Level>`), seen from the usual camera direction (yaw 45). After a walk map or its monsters change: `python game/unreal_export/paint_maps.py <map>`, then run `import_maps.py` in the editor. The painter also writes `Content/WalkMaps/<Level>.txt`, the numbers that place the hero and the marks. A level without a painted map is photographed as before.

## Teleport list (big map, `V42`)

At the left of the big map: the maps with a `game_map.teleport_level`, for example Land City and Water City at 70, Cinder Forum at 200, Ravnsfjord at 300, Hinokawa at 400, Port Mercy at 500 and Meridian at 600. Free. The server checks the level (`World.mapTravel`) and sends the list with the login answer; other maps stay off the list until they get a level. The debug menu's teleport stays free of levels, for testing. Rifle and Mage start in Water City (43, 46), Warrior and Medic in Land City (209, 54): `AdminModel.HeroClass.home` and `startOf` in the admin page's `app.ts`.

## The shallow lake of Land City

Walkable tiles with attribute bit 16 (`build_walkmap.py`, `LAKE_AT`): the ground is 35 cm lower, level, with see-through water 10 cm under the shore. A portal at tile 108,116 leads to Water City's spawn tile; the portal there at 43,40 (safe zone) leads back to 111,116 (`World.PORTALS`; drawn by `add_return_portal.py`).
