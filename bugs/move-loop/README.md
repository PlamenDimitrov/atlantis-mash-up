# Move loop

**Status: fixed in code, waiting for the player to confirm.** If it happens again, capture the log and sample the hero live (see below).

## What happens

The hero walks back and forth between two neighbouring tiles by itself and does not stop. The player is not giving a new order.

## Reports

| When | Hero | Tiles (server numbers, as shown on the minimap label) | Notes |
|---|---|---|---|
| Earlier, before the 2026-12-18 report | Warrior | not noted | Could not be reproduced. See "Changes made" |
| 2026-12-18 | Not noted | (57, 254) and (58, 255) | The loop flips between a tile and its diagonal neighbour, two tiles from the northern edge of the map (server tile 255 is the last one) |

Server tile = client tile + 128, so (57, 254) is client tile (-71, 126).

## What we know

- Movement is server authoritative. The client walks by itself and the server walks the same path. The server puts the client back when they disagree by more than 4 tiles, or by more than 1 tile while the hero stands still. See `architecture/game-mechanics/movement/README.md`.
- The client sends a goal as one byte per axis (server tiles 0 to 255). The game used to let a hero aim past tile 127, and the wire format squeezed that goal onto the edge tile, so the two sides could disagree about where the hero was going.
- Both reports can be explained by a disagreement between the client and the server, but this has not been proven for either one.

## Log evidence (2026-12-18, 10:21)

The game log showed the loop at the northern edge. The hero stood on client tile row 128, one past the last valid tile (127). Every frame the game alternated between two orders, "go to y 127" (the clamped goal) and "stop on y 128" (its own tile), about 8 orders in 130 ms, until the player moved away. Cause: the Blueprint let the hero step onto tile 128 (the floor reaches 128 m), the wire format can only describe tiles up to 127, and the clamp from the first fix only covered the goal, not the hero's own tile.

Fixes after this log: the hero is put on the nearest valid tile when it stands outside the map, orders are limited to 10 per second, and `BP_TopDownCharacter.StepNext` refuses a step outside tiles -128 to 127. The rule: the server's tile is the truth; when the two sides disagree or the client state cannot be described to the server, the client adopts the server's tile instead of negotiating.

## Cause found (2026-12-18, second log)

Caught live in the editor: the hero flipped between two tiles while the server link logged nothing at all (so a client-only loop). The server log showed the player had just switched hero (rifle to mage) while the rifle was walking. The hero was still the rifle one, standing where it had been walking, so the switch (`PendingPlace`) was never applied.

Mechanism, in `UServerLink::Follow`: while a hero is mid-step and has to be placed (new hero, or a correction), the game asks it to stop "at the next tile" by writing the goal. It wrote `TileX/TileY`, which is the tile the hero is *leaving* (the Blueprint updates the tile at the end of the step). At the end of the step the hero turned back toward it, got the same kind of order again, and so on, never standing still, so the placement never happened. `GridStop` in the controller already does this correctly: it uses `NextX/NextY` while stepping. Fix: the same, in `Follow`. This also explains the earlier warrior loop (a hero switch or correction while walking). Not yet confirmed by the player.

## Main suspect (edge of the map)

Aiming past the edge of the map. A goal outside tiles -128 to 127 reaches the server as the edge tile, while the client keeps stepping toward the real goal and gets put back, then walks again.

## Changes made (none confirmed to fix it)

- Warrior report: after a correction the client forgets its old order (`SentGoal` reset), so it tells the server to stop where it was placed. Without that, the server kept walking and pulled the hero back again and again.
- 2026-12-18 report: `UServerLink::Follow` in `unreal/AtlantisMashUp/Source/AtlantisMashUp/ServerLink.cpp` now clamps the goal to tiles -128 to 127 before anything is sent.
- 2026-12-18: two log lines were added to the same file, to see what happens next time.

## What to capture when it happens

1. Note the hero, the map, and the two tiles it flips between.
2. Do not restart the editor yet.
3. Find the log lines (they are written to `unreal/AtlantisMashUp/Saved/Logs/AtlantisMashUp.log`, or the newest `AtlantisMashUp-backup-*.log` once the editor is closed):

```powershell
Select-String -Path "unreal\AtlantisMashUp\Saved\Logs\AtlantisMashUp*.log" -Pattern "ServerLink: (move|put back)" | Select-Object -Last 60
```

   - `ServerLink: move A,B -> C,D` is every order the client sends (client tiles).
   - `ServerLink: put back from A,B to C,D (server goal E,F, off N)` is every time the server pulled the hero back.
4. Check whether the loop is a repeating "put back" (the server is pulling), a repeating "move" (the client keeps sending orders), or neither (a client-only step loop in `BP_TopDownCharacter.StepNext`).
5. If neither of those two log lines repeats, read `StepNext` and `GridOrder` in `BP_TopDownCharacter` next.

## Ideas if the log points at the server

- The server has no walk map, so it never knows about walls. A wall that stops the client but not the server can create a pull-back loop.
- The server accepts any goal, including tiles that are not walkable.

## Report 2026-12-19: to and fro after clicking a monster

- Seen by the player: after clicking a mob the hero moved between two tiles for a while.
- Cause (from the code): the chase in `UServerLink::FightInput`, once in range, ordered the hero to `TileX/TileY`. In the middle of a step that is the tile being left, so the hero walked back, and the next order sent it forward again.
- Fix: range is measured from `NextX/NextY` while stepping, and an order is sent only when the goal differs from the wanted tile. Not yet confirmed by the player.
