# Real-time optimizations

**Status: proposal, written 2026-12-20.** Four common techniques for hiding network delay (client prediction, server reconciliation, interpolation and lag compensation), compared with what the game already does, and what is worth adding.

The server ticks at 20 Hz (`TICK_MS = 50` in `World.java`). Read `../movement/README.md` and `../communication/README.md` first.

## Does 20 Hz look dead?

No. Nothing *moves* at 20 Hz: every hero and mob walks continuously on the client between tile centres. 20 Hz only means that a change can *start* up to 50 ms late. Original MU and WoW private servers ran at similar or slower rates.

What players notice is the delay between pressing a button and seeing a reaction. Points 1 and 2 below are about that.

## 1. Client prediction

**Built (movement).** The hero starts walking the moment the player taps. `ServerLink` sends `Move` and does not wait for an answer.

**To add: predict the attack start.** When the player attacks and the target is in range by the client's own tile rule:

- start the aim pose or wind-up at once;
- show the shot, the damage number and health only when the server's `Damage` arrives.

The animation is only for show, so a wrong guess costs nothing. Today the hero waits about one round trip before it swings, and players feel that delay more than they feel 20 Hz.

## 2. Server reconciliation

**Built, but rough.** In `UServerLink` (the `State` handler in `ServerLink.cpp`), the client is put back on the server's tile:

- when it is more than 4 tiles off, or
- when it is more than 1 tile off while both sides stand still.

The 4-tile slack is there because the server's tile is always a little *behind* the client, by about the ping. Comparing it with the client's *current* tile therefore needs a wide margin.

**To add: compare against history.**

- `Move` already carries a `Seq`, and `State` echoes `ackSeq`.
- The client keeps a short history of its own tiles (the last 1 to 2 seconds, with the time and seq of each).
- When a `State` arrives, the client compares the server's tile with where *it was* when the server worked out that tile, not where it is now.
- The allowed gap can then shrink from 4 tiles to 1. Real disagreements (a wall the client did not know about, a speed hack) are caught at once.
- This also stops put-backs that loop or come late, the kind seen in `bugs/move-loop/`.

**To add: soft correction.**

- A gap of 1 or 2 tiles: walk the hero to the server's tile at normal speed instead of jumping it there.
- A large gap: jump, as today.

## 3. Interpolation (other heroes and mobs)

**We already do something better for a tile grid.** Classic interpolation draws others about 100 ms *in the past*, between two received positions, which adds delay.

We send *intentions* instead: `Actor` and `MobActor` carry tile, goal and gait, and the client walks the hero or mob there at the known speed (`OtherHeroes.cpp`). Others already move smoothly between updates, with no added delay. **Do not add an interpolation buffer.**

**To add:**

- **A tick stamp on `Actor` and `MobActor`.** The client skips ahead by the time the message spent in transit, so others appear where they really are now. This is a protocol change in `server/protocol/messages.json`, and both sides are regenerated.
- **Soft correction for small gaps**, the same as for the player's own hero.

## 4. Lag compensation

**Mostly not needed.** Rewinding positions is a shooter technique: the player aims at a point, and the server checks the point where the target *was* on that player's screen.

Our combat targets an object, not a point. The client sends `Attack(targetId)` and the server checks range on tiles and swings, so nothing is aimed and nothing needs rewinding.

**The one place it matters: the range check.**

- What goes wrong: on the player's screen the mob is at range 6; on the server it has just stepped to 7, so the hero walks in again.
- Fix: the server keeps each mob's last few tiles (about 10 ticks, 500 ms, a few bytes per mob). The range check passes if the mob was in range at any of those within the last ~150 ms.
- Keep that window short. Rewinding always helps the attacker and hurts the one being hit.

**No rewind for area hits.** The Bloody Grenade and Cetus's splash burst on the server's tiles, so stepping out of them stays fair.

## Order

| # | Change | Where | Notes |
|---|---|---|---|
| 1 | Correction from the tile history, plus soft correction | Client: `ServerLink.cpp`, `OtherHeroes.cpp` | C++ change; needs an editor restart |
| 2 | Predicted attack wind-up | Client | Shows only; the server still decides the hit |
| 3 | Tick stamp on `Actor` and `MobActor` | `messages.json`, both sides | Protocol version goes up |
| 4 | Mob tile history for range checks | Server: `World.java` | Only if near-range misses annoy players in play-tests |

## Not measured

- The actual ping and jitter on a phone over mobile data.
- How often put-backs happen today. Count the `ServerLink: put back` log lines before and after change 1.
