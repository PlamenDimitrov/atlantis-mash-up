# Optimizations v2: details

Explains every point of the [main plan](README.md), under the same numbers. Tasks are ticked only in the main plan.

"Today" describes the code as read on 2026-12-23. Check it again before starting a point, because the code moves on. Numbers are **estimates or first guesses** unless marked "measured".

## Principles

1. **Calculating and sending are separate.** The server works out the game 20 times a second (every 50 ms), always. How often it sends can differ per player.
2. **Never lower the 20 Hz to save load.** Attack timing and movement would change for everyone. First send less, then open another gate.
3. **The network mode never changes a result.** Hits, deaths and drops are the same in every mode.
4. **The game loop stays on one thread** and never waits for the network or the database. That needs no locks, and no two threads can double an item. If one thread is ever too slow, run one loop per gate ([9.4](#p9-4)).
5. **Async is the normal way, not a problem.** The phone sends an order and shows its own movement at once; the server answers when it is ready; the phone corrects itself. What does not suit real time is waiting for an answer before anything moves.
6. **Measure before and after every phase.** If a change does not help, take it out.

---

## Phase 1: Measure

<a id="p1-1"></a>
### 1.1 Counters in the server

**Today:** the server counts nothing. Traffic could only be measured from outside, for the whole server together.

**Do:** count, per second:

| Group | Counters |
|---|---|
| Traffic, total and per hero | packets and bytes out and in; messages and bytes per message type |
| Game loop | tick time: average, 99 %, longest |
| Database | operations, time per operation, length of the waiting queue |
| World | heroes online, monsters awake, hits, kills |

Add the headers, so the numbers match what a phone pays for: 28 bytes per packet for UDP and IP, about 66 for TCP with TLS and WebSocket (estimate). Counting must cost next to nothing: plain numbers in the game loop, read once a second.

**Done when** the counted bytes agree with the operating system's network counters within a few percent.

<a id="p1-2"></a>
### 1.2 Performance view on the admin page

**Do:** a view in the admin **Network** tab with the counters of 1.1: the totals, a line over the last minutes, and a table per hero. Later it also holds the mode switch ([6.2](#p6-2)).

**Done when** a change in the game, such as a faster attack speed, can be seen there within a few seconds.

<a id="p1-3"></a>
### 1.3 Named test runs

This is what makes our changes comparable.

**Do:** a "Start run" button with a name (for example "joined packets, fast Rifle") and a length, one minute by default. At the end the averages are saved with: date, server version, network mode, map, heroes online, attack speed, and the counters. Two runs can be shown side by side with the difference in percent.

**Rules for a fair comparison:** same hero, place, gear and mode, change one thing at a time, and at least one minute.

**Done when** two runs can be compared on the page after a server restart.

<a id="p1-4"></a>
### 1.4 Simulated players

**Do:** a separate program that logs in 50, then 200 test heroes over a real TCP connection. They walk, attack and change direction like players. Two set-ups: spread over the map, and all in one place.

The wandering bots on the admin page do not do this job: they have no connection, so they cause no sending.

**Rules:** only against a test server on this PC, with test accounts, never with real players online.

**Done when** 50 test heroes fight for 5 minutes and the numbers are in the main plan.

<a id="p1-5"></a>
### 1.5 Baseline

**Measured on 2026-12-23**, one Rifle farming in WaterCity, one minute each, same place:

| | Attack speed about 2,090 | Attack speed 100 |
|---|---|---|
| Packets, server to game | 71.5/s | 39.3/s |
| Traffic, server to game | 11.9 MB/hour | 6.0 MB/hour |
| Average packet | 46 bytes | 42 bytes |
| Packets, game to server | 12.2/s | 1.8/s |
| Kills | 4.6/s | 0.7/s |
| Database operations, reads included | 24/s | 7/s |

**What it shows:**

- Headers are 28 of the 42 to 46 bytes per packet: joining packets comes before anything finer.
- About 39 packets a second are there almost without fighting. The likely cause is the full repeat of every monster in view each second.
- Each extra kill costs about 8 packets and 4 to 5 database operations.

**How it was measured:** the UDP packet counter of the server's container (`/proc/net/snmp`), and bytes sent by the server minus bytes received by the database. Database operations are committed transactions, so other small users of the database are included.

These runs were over **UDP**.

**Do:** repeat it over TCP with the counters of 1.1, and add the runs with 50 and 200 simulated players.

---

## Phase 2: Database in batches

<a id="p2-1"></a>
### 2.1 Health, position, experience and quest progress in memory

**Today:** every monster hit on a hero saves its health (`saveHp`). Every kill reads and writes experience (`addExp`) and may write quest progress (`saveQuest`). All of it goes through the one `hero-store` thread, where logins and items wait too.

**Do:** while a hero is online, the server's memory is the truth for these values. Save them every 5 seconds and at logout, all heroes in one batch.

- Level-ups are worked out in memory, so the player sees them at once.
- Save experience as an **addition**, not a total, so a change made on the admin page is not overwritten.
- If a save fails, keep the amounts and try again.

**Done when** the database operations per kill are close to zero in a test run.

<a id="p2-2"></a>
### 2.2 Gold from monsters in memory

**Today:** every gold drop is its own write (`addGold`), about 2 seconds after the kill.

**Do:** the same as 2.1, also saved as an addition. Spending gold, trades, items, stones and upgrades stay as they are: saved **at once**, in one transaction.

<a id="p2-3"></a>
### 2.3 Save before reading

**The danger:** equipping, upgrading, attribute points, a skill reset and the reread of the hero list all read the hero from the database. An old value there would overwrite the newer one in memory.

**Do:** save the hero's waiting values first, in the same queue, before any work that reads or spends them. One function for this, used everywhere.

**Done when** a test gains gold and spends it within the same second, and the sum is right.

<a id="p2-4"></a>
### 2.4 Event log as one batch

**Today:** `EventLog` collects rows for 2 seconds, then still inserts them one by one.

**Do:** one batch insert for all collected rows.

<a id="p2-5"></a>
### 2.5 Crash test

**Do:** stop the test server hard while heroes fight, start it again, compare.

**Done when** at most 5 seconds of health, position, experience, quest progress and monster gold are lost, and no item, trade or upgrade is lost or doubled.

---

## Phase 3: TCP only, joined messages

**Decided (user, 2026-12-23): the game uses TCP only.** UDP is removed after the phone test.

**Why TCP fits this game**

- **Nothing gets lost and the order is kept.** Today a lost UDP packet can lose a drop or a damage message, because only `Move` is resent.
- **No repeats needed.** Everything in view is repeated each second only because UDP can lose packets ([4.3](#p4-3)).
- **Encryption is standard** (TLS). For UDP it is not built.
- **One connection** to build, test and fix, instead of two.

The reason is not the 20 Hz: both can do that.

**The price:** when a packet is lost, everything behind it waits for the resend. On weak mobile data this can be a freeze of roughly 0.2 to 1 second, then a burst. What softens it:

- the player's own hero keeps moving, because the client predicts it;
- heroes and monsters keep walking to their known goal ([4.2](#p4-2));
- newer values replace waiting ones ([3.3](#p3-3)).

It hurts most in fast PvP.

<a id="p3-1"></a>
### 3.1 Phone test: TCP against UDP

**Today:** the game already runs over a WebSocket when "Use TCP (skip UDP)" is ticked.

**Do:** on a real phone, 10 minutes of fighting on each connection: on Wi-Fi, on mobile data, and with a weak signal. Note freezes and how long they last. A phone on the USB cable does not count, because the cable loses nothing.

A phone on mobile data needs a server it can reach from the internet. So this test needs either the rented server **with encryption**, or a phone that shares a weakened Wi-Fi with this PC. The admin page must never be reachable from outside. A cheap way is a test server at AWS: see [Test server](#test-server-at-aws).

**Done when** the user says TCP feels good enough. If not, stop and talk before 3.6. Points 3.2 to 3.5 are useful in both cases.

<a id="p3-2"></a>
### 3.2 Joined format

**Today:** every message is sent on its own, 14 to 18 bytes of content with a much larger header around it.

**Do:** one WebSocket message holds several game messages, each with its length, up to about 1,200 bytes. What does not fit goes into a second one.

`Protocol.java` and `GameProtocol.h` are generated from `server/protocol/messages.json`. Change the generator, never the generated files. The protocol version goes up, so server and client are released together.

<a id="p3-3"></a>
### 3.3 One outbox per player on the server

**Today:** `TcpFallback.java` sends one WebSocket message per game message.

**Do:** `send` puts the message in the player's outbox. At the end of the tick the outbox is sent as one, so this adds no noticeable delay.

- **A newer position or health replaces the waiting one** of the same thing. Events such as a hit, drop or death are never replaced.
- **Never pile up.** While the last send to a slow phone is not finished, keep collecting in the outbox instead of sending more. Data already given to the system cannot be replaced any more, so keep that part small.
- If a phone takes nothing for about 10 seconds (first guess), close the connection. The hero stays in the world as with any lost connection.

<a id="p3-4"></a>
### 3.4 Client reads several messages

**Do:** a loop over the messages in one WebSocket message. An unknown or damaged message closes the connection with a clear reason; it must never crash the game.

After a freeze many messages arrive together. Positions go straight to the newest one, and old damage numbers are skipped or shown quickly.

<a id="p3-5"></a>
### 3.5 TCP set up for a game

- **No built-in delay:** TCP can hold small messages back to join them (Nagle). Switch that off on both sides (`TCP_NODELAY`) and check that it really is off. We join messages ourselves. Without this setting a packet can wait for the phone's answer to the one before.
- **Small send buffers on the server:** the buffer is a waiting line. If it is long, a slow phone first gets old news, such as where a monster was 2 seconds ago. Set a small limit per connection, and leave the rest in our outbox, where newer values replace old ones ([3.3](#p3-3)). First guess: 16 KB, about 2 seconds at 8 KB/s; try smaller values in the phone test. Too small slows down the full picture after joining.
- **What no setting can fix:** one lost packet holds up everything behind it (head-of-line blocking). It can only be hidden, as described at the start of this phase.
- **Encryption:** `wss` on port 443, the same as login. Until then the server stays on 127.0.0.1.
- **Dead connections:** without the repeat each second, silence is normal. Send a small ping every few seconds and reconnect when no answer comes.
- **Reconnect:** a change from Wi-Fi to mobile data ends a TCP connection. The client reconnects by itself with the same session and gets one full picture.
- **Orders are not counted twice:** keep the number on `Move`, because an order can be sent again after a reconnect, and the client's prediction needs it.

<a id="p3-6"></a>
### 3.6 Remove UDP

**Only after 3.1 is passed.**

- Server: `UdpServer.java`, port 8096, and the resend of `Move` that only UDP needs.
- Client: the UDP socket, the 2 seconds of trying UDP first, and the "Use TCP" box.
- WSM gateway: the UDP forwarding.
- Documents: [communication](../server/communication/README.md), [login](../game-mechanics/login/README.md), [accounts](../server/accounts/README.md), [hosting](../hosting/README.md), `server/README.md` and `wsm/README.md`.

**Keep the split** between the connection and the game rules (send replaceable, send must-arrive, receive). Then UDP could come back, for example for PvP, without touching the rules.

<a id="p3-7"></a>
### 3.7 Measure

**Expected** for the fast Rifle, worked out from the UDP baseline of 11.9 MB/hour: about **7 MB/hour** at 10 sends a second and about 6 at 5 a second. This is before phase 4. A TCP packet has a larger header (about 66 bytes with TLS and WebSocket, against 28 for UDP), so joining matters even more.

Also measure how long data waits in the outbox, on Wi-Fi and on mobile data.

---

## Phase 4: Fewer updates

<a id="p4-1"></a>
### 4.1 Do not send health twice

**Today:** a hit sends `Damage`, which holds the monster's new health. The changed health then also causes a full `MobActor`.

**Do:** do not send `MobActor` when only health changed and that player got the `Damage`. Over TCP the `Damage` cannot get lost. A player who did **not** get the `Damage` ([4.4](#p4-4)) still needs the health.

<a id="p4-2"></a>
### 4.2 Plans, not steps

**Today:** heroes and monsters are sent again at every tile, about 5 times a second while running, although the message already holds the goal.

**Do:** send only when goal, speed or state changes, or when the walk stops earlier than planned. The client walks there by itself.

**Watch out for chasing monsters:** their goal is the hero's tile, which changes at every step. Send "chases hero 7" once instead, and let the client follow that hero.

**Done when** monsters and other heroes stand within 1 tile of their server position in a test, also after a short freeze of the connection.

<a id="p4-3"></a>
### 4.3 No repeat each second

**Today:** everything in view is sent in full each second, because a UDP packet can be lost and the client forgets things after 3 seconds of silence.

**Do:** over TCP this is not needed. Send the full state once when something **enters** the view, changes after that, and one "leaves view" message. The client removes a thing only then, no longer after 3 seconds.

After a reconnect the client forgets everything and gets one full picture.

This is probably the largest saving for a player who stands or farms slowly. It can only be switched on for TCP: as long as UDP is still in use, UDP players need the repeat.

<a id="p4-4"></a>
### 4.4 Limit other players' hits

**Today:** `tellDamage` sends every hit to everybody within 32 tiles, without a limit.

**Do:** always send a player's own hits, given and received, and those of the party later. Of the rest, only the nearest ones; first guess: the 10 nearest attackers.

<a id="p4-5"></a>
### 4.5 Measure

One slow and one fast Rifle as in the baseline, and 50 simulated players in one place.

---

## Phase 5: Grouped hits

The idea (user, 2026-12-23): nobody can see 10 separate hits a second from a player nearby, so they can arrive together.

<a id="p5-1"></a>
### 5.1 What may wait and what may not

| What | Pace |
|---|---|
| The player's own hits, damage taken, own health | At once: next tick |
| Deaths, skill warnings, an attack by another player, drops, level up | At once |
| Hits of nearby players | Grouped, 4 times a second |
| Hits of distant players | Grouped once a second, or not sent |
| Positions | When the plan changes ([4.2](#p4-2)) |

"At once" is the same in every network mode.

<a id="p5-2"></a>
### 5.2 The group message

Attacker, target, number of hits, misses, total damage, health left, and flags such as critical. For example: "Rifle hit Crab: 3 hits, 450 damage, health 40 %".

One group replaces up to 3 `Damage` messages of an attacker with 10 hits a second.

<a id="p5-3"></a>
### 5.3 The client spreads them out

**Not all in one frame.** That looks like a freeze and then a burst. The client plays the hits evenly over the next 250 ms, so it looks like steady fast fire, slightly late.

If many groups arrive, it draws fewer shots but keeps the right total damage number. This also saves drawing work on a slow phone.

<a id="p5-4"></a>
### 5.4 Order with deaths

A death is sent at once, so it can overtake a group. When something dies, send its waiting group first, in the same packet. The client then shows the last hits quickly and lets it fall. Never show damage on something already dead.

<a id="p5-5"></a>
### 5.5 Measure and look

**Measure the trade-off, do not assume it.** Packing has two separate steps, so test them separately:

- **Joining** ([3.2](#p3-2)): several messages in one packet. Nothing waits longer than the tick.
- **Grouping** (5.2): several hits become one message. Saves more, but the hits are seen later.

**What we give up:** a longer wait before a hit is seen, single damage numbers, health bars that drop in bigger steps, and more code with more ways to go wrong.

**Expected** content for one viewer with 40 attackers nearby, in KB/s. Calculated with 18 bytes per joined hit and 22 per group, without packet headers:

| Attack speed | Joined, no groups | Groups 4 times a second | Groups once a second |
|---|---|---|---|
| 100 (0.6 hits/s) | 0.45 | 0.55 | 0.55 |
| 400 (2.5 hits/s), the proposed cap | 1.8 | 2.2 | 0.9 |
| about 2,000 (10 hits/s) | 7.2 | 3.5 | 0.9 |

- **Groups of one hit cost more than a normal hit.** So send a group only for 2 hits or more.
- **With a cap of 400 ([7.1](#p7-1)), 4 groups a second save nothing.** Only slower groups or very fast attacks do. So decide the cap first; phase 5 may not be needed at all.

**Test runs** ([1.3](#p1-3)), with 40 simulated attackers around one hero, at attack speed 100, 400 and 2,000:

1. Every hit on its own, as today.
2. Joined only.
3. Joined and grouped every 100, 250, 500 and 1,000 ms (a global server setting).

Note for each run: packets and KB per second, tick time, time from the hit on the server to the number on the screen (average and 95 %), and frame rate on the slow phone. Repeat runs 2 and 3 with a weak signal.

**How to decide:** take the shortest wait after which longer waiting saves little. **Keep grouping only if it saves at least 20 % of the total traffic in a crowd** (first guess) and the user sees no difference: another player's fast Rifle must still look like continuous fire. Otherwise leave it out.

---

## Phase 6: Network speed modes

<a id="p6-1"></a>
### 6.1 A sending pace per player

**Do:** each player has a mode that says how often the outbox is sent:

| Mode | Packets a second | Meant for |
|---|---|---|
| **Fast** | 20, every tick | Boss, PvP, good connection |
| **Normal** | 10, every 2nd tick | Usual play |
| **Low** | 5, every 4th tick | Weak connection, big crowd, busy server |
| **AFK** | about 0.3 | [Safe mode](../optimizations/afk-safe-mode/README.md) |

Messages that may not wait ([5.1](#p5-1)) are sent at the next tick in Fast, Normal and Low, and take the rest of the outbox with them. So a player who fights fast gets more packets than the table says. That is intended.

Spread the players over the ticks, so that not everyone in Normal is sent to in the same tick.

<a id="p6-2"></a>
### 6.2 Setting the mode on the server

**Do:** a switch on the performance view:

- for the **whole server**: Auto, Fast, Normal, Low;
- for **one hero**: the same, which goes before the server's setting. So two heroes can be compared side by side.

It works at once, without a restart, and is written into every test run ([1.3](#p1-3)). Only the admin page can set it. After a server restart it is Auto again, so a test setting is not forgotten.

**Until 6.4 is built, Auto means Normal.**

<a id="p6-3"></a>
### 6.3 Metrics per mode

**Do:** show, per mode: heroes in it, packets and bytes per hero, delay in the outbox, tick time. Then run the same test in Fast, Normal and Low and put the results in the main plan.

**The question to answer:** can a player feel the difference between Fast and Normal? If not, Normal is enough nearly everywhere.

<a id="p6-4"></a>
### 6.4 Automatic mode

**Signals:** how long data waits in the outbox, round-trip time (from the ping), number of heroes nearby, and the server's tick time.

First guesses:

| Go down one mode when | Go up one mode when |
|---|---|
| Data waits in the outbox for more than 0.3 seconds, for 3 seconds | Everything is fine for 15 seconds |
| Round-trip time doubles against the player's usual one | |
| More than 40 heroes in view | |
| 99 % tick time above 10 ms (the goal in [hosting](../hosting/README.md)): all players | |

- **Down quickly, up slowly,** so it does not jump back and forth.
- A boss fight or PvP raises the mode to Fast, unless the connection or the server is the problem.
- The server decides. The phone only answers the ping, so it cannot choose a mode to gain an advantage.

<a id="p6-5"></a>
### 6.5 Connect safe mode

AFK becomes the fourth mode. Its rules are in [AFK safe mode](../optimizations/afk-safe-mode/README.md). It needs Auto farming to run on the server first.

---

## Phase 7: Attack pace

<a id="p7-1"></a>
### 7.1 Highest attack speed

**Today:** `swing()` has no upper limit. A speed of 2,090 asks for a hit every 76 ms, which the 50 ms ticks cannot do evenly.

**Do:** a cap on the server, first guess **400** (a hit every 400 ms, 2.5 a second). The reason is balance, readable fights and the database, not traffic: twice the speed is only twice the hit messages.

**Ask the user first:** it changes how the game plays.

<a id="p7-2"></a>
### 7.2 Attacking while moving

**Today:** the server already allows it. `heroAttack` does not check whether the hero walks, and a move order does not clear the target.

**To do in the client:** legs that run while the upper body attacks, and a joystick that does not cancel the attack.

**Traffic:** `Damage` stays the same. `Move`, `Actor` and `MobActor` grow, because monsters chase. Do [4.2](#p4-2) first.

**Balance:** ranged heroes could run from melee monsters without being hit. First guess: 60 to 70 % speed while attacking. **Ask the user first.**

---

## Phase 8: Gates

A **gate** is a copy of a map with its own monsters and bosses, so players have space to farm. The idea is decided; the numbers are first guesses.

**What it saves:** players get updates only from their own gate. An empty gate costs almost nothing, and the walk map is shared.

<a id="p8-1"></a>
### 8.1 Decide the open questions

- A daily limit on boss rewards? Five gates mean five times the bosses, and players jump between gates to kill each one. Proposed: rare drops from the first 3 kills of each boss a day, then only gold and experience. Upgrade stones already have a limit (`ItemService.STONES_A_DAY`).
- May players choose their gate, or does the server?

<a id="p8-2"></a>
### 8.2 Map and gate instead of only map

**Today:** a place is only a `mapId`. Heroes, monsters, visibility, damage, flying shots and saved positions all use it.

**Do:** one "place" value (map and gate) everywhere, with a single gate per map, so players notice nothing. New code should use it from then on.

<a id="p8-3"></a>
### 8.3 Opening and closing

- About 30 heroes per gate, plus 10 places for friends.
- One gate per map at first. The next opens when all are about 80 % full, so the game does not feel empty.
- Send nobody new to a nearly empty gate and close it when the last hero has left. Never throw anyone out.
- **The town** stays one shared copy for as long as possible.

<a id="p8-4"></a>
### 8.4 Joining and switching

- Joining is automatic and prefers the party's or guild's gate.
- Switching only out of combat, with a wait of 30 to 60 seconds. Otherwise it is used to escape PvP and to hop between bosses.
- The gate number is shown on the minimap label. A gate list only if 8.1 allows choosing.

<a id="p8-5"></a>
### 8.5 Bosses

- The daily limit from 8.1.
- A large world boss opens in **Gate 1 only**, as an event where people meet.
- A boss should last long enough to fight over ([bosses](../game-mechanics/bosses/README.md)), so gates must not make it easy to find an empty one.

---

## Phase 9: Processor

Last, because the processor is not the limit today. Phase 1 may show otherwise.

<a id="p9-1"></a>
### 9.1 Cell grid

**Today:** every player is compared with every monster and hero, and every step looks through all of them to see whether a tile is taken (`heroOn`, `mobOn`).

**Do:** 8 × 8 tile cells per map and gate. Visibility, damage, nearest hero and taken tiles look only at nearby cells.

<a id="p9-2"></a>
### 9.2 Monsters think only near players

**Today:** one hero on a map wakes all its monsters.

**Do:** only monsters in cells near a hero think and wander. One that is chasing or walking home finishes first.

<a id="p9-3"></a>
### 9.3 Reload one hero, not all

**Today:** all heroes, offline ones too, are reread from the database every 2 seconds.

**Do:** the admin page tells the game which hero changed, and only that one is reloaded.

<a id="p9-4"></a>
### 9.4 One loop per gate, only if needed

If one thread cannot keep 99 % of the ticks under 10 ms, give each gate its own loop. Moving a hero between gates and party features then need care, so do not do it early.

---

## Phase 10: Fog of war

The idea (user, 2026-12-23): the player sees clearly around the hero. Beyond that lies a slightly tinted fog, so it is obvious where the view ends. The camera can be turned freely, but far monsters are not shown and cost no traffic.

**Why it is good for this game**

- **Turning the camera costs nothing:** the circle is around the hero, not around the camera. No message is needed when the player looks around.
- **It hides the edge.** Without fog, monsters would pop up out of nothing when less is sent.
- **Fair:** everyone sees equally far, with any camera angle, screen or zoom. A cheat program cannot show what the phone never got.
- **The phone draws fewer monsters.**

<a id="p10-1"></a>
### 10.1 The view circle

**Today:** the server sends everything within 32 tiles (`VIEW_TILES`), as a **square**, so up to 45 tiles away in the corners. At the normal camera angle (50 degrees) the middle of the upper screen edge is only about 15 tiles away. With a low camera (down to 15 degrees) the player looks far beyond that.

First guesses, in tiles from the hero (1 tile = 1 metre):

| Distance | Server | Player sees |
|---|---|---|
| 0 to 16 | sends | clear |
| 16 to 18 | sends, as a **reserve** | fog, nothing in it |
| 18 to 20 | sends nothing new; what is already known stays | fog |
| beyond 20 | "leaves view" | fog |

- **The reserve of 2 tiles** is for smooth play: the monster is already loaded when it comes out of the fog. A hero and a monster running towards each other close 2 tiles in about 0.25 seconds. That covers normal delay, not a freeze of a second.
- **Two borders, 18 in and 20 out,** so a monster walking along the edge does not come and go all the time.
- **16 is more than anything needs today:** the longest hero attack is 7 tiles, a monster notices a hero at 8, and Auto hunts within 10.

**Set on the server, for everyone** (user, 2026-12-23): the clear distance, the reserve and the "leaves view" distance are global settings on the admin page, next to the network mode ([6.2](#p6-2)).

- A change works at once, without a restart or a new app version. The server tells every phone the clear distance at login and when it changes, and the phone draws the fog there. The phone never chooses it.
- The settings are saved, so they survive a restart, and are written into every test run ([1.3](#p1-3)).
- The server refuses values that break the game: a clear view below 12 tiles (Auto hunts within 10), or "leaves view" not beyond the reserve.
- Later, if needed: a different value per map, for example a shorter view in the Under Labyrinth.

**Open: walls and cliffs.** Start with a simple circle. Hiding what stands behind a wall looks better, but the server must work out lines of sight and monsters appear suddenly at corners. Decide after seeing the circle.

<a id="p10-2"></a>
### 10.2 The server sends only the circle

**Do:** a real circle instead of the square, for everything with a place: monsters, heroes, hits, shots and drops. Use one function for all of them, so nobody gets a hit on a monster they do not know.

- Builds on "enters view" and "leaves view" ([4.3](#p4-3)). Over UDP with the old repeat, only the smaller circle works.
- The cell grid ([9.1](#p9-1)) makes finding them cheap, but is not required.
- The circle is **the same in Fast, Normal and Low**. A mode changes how often is sent, never how far a player sees. AFK mode has its own rules.

<a id="p10-3"></a>
### 10.3 The client hides and fades

**Do:** the client shows a monster or hero only within the clear 16 tiles, measured from its own smooth hero position. Let it fade over about 1 tile instead of switching on and off. In the reserve it is loaded but not drawn, and cannot be tapped or picked by Auto.

If something arrives late and is already inside the clear area, fade it in quickly too.

After a teleport or reconnect the circle moves at once, and everything old is forgotten.

<a id="p10-4"></a>
### 10.4 The tinted fog

**Look:** the ground, walls and props stay visible in the fog, darker, less colourful and slightly blue, with a soft edge of about 2 tiles. The player must see the difference, but still find the way.

**How:** two ways to try, and measure both on the slow test phone:

1. **In the materials:** the hero position is one shared value, and the map's materials tint themselves by distance to it. Probably the cheapest, but every map material needs it.
2. **One effect over the whole screen:** easier to add, but usually expensive on phones.

Unreal's normal distance fog does not fit: it is measured from the camera, not from the hero.

Far decorations and effects in the fog can be switched off as well, which saves drawing work. The minimap keeps showing the whole map, without monsters outside the circle.

<a id="p10-5"></a>
### 10.5 Exceptions

- **Bosses:** perhaps visible from farther away, as a dark shape in the fog. It is one monster, so it costs little. **Open question.**
- **Party members:** a dot on the minimap, sent about once a second. Not their monsters.
- **Whoever attacks the player** is always sent, even from outside the circle.
- A new skill or monster with a range above 16 tiles needs a larger circle, or must not exist.

<a id="p10-6"></a>
### 10.6 Measure and look

**Expected:** monsters sent to a hero standing in a camp, worked out on 2026-12-23 from the camp places in the database, at most 40 each:

| Map | Today, 32 tiles | Circle of 18 tiles | Less |
|---|---|---|---|
| 1 LandCity | about 28 | about 24 | 10 % |
| 2 WaterCity 1 | about 20 | about 12 | 40 % |
| 3 Under Labyrinth | about 40 | about 27 | 30 % |

So the gain in monster traffic is useful but not huge, because camps are tight and close together. The larger gains are fewer things to draw, and hits of other players in a crowd: a circle of 18 tiles has about a quarter of today's area.

**Test:** the same hero and place with 32 and 18 tiles, at normal and at low camera angle, and running towards a camp. **Done when** nothing pops up inside the clear area on a normal connection, the frame rate on the slow phone is not worse, and the user likes the look.

---

## Hosting for 200 players online

Prices per month before VAT, seen on 2026-12-23, mostly on comparison sites. **Check the provider's page before ordering.** Server prices rose sharply in 2026.

| Option | Server | With backups and domain |
|---|---|---|
| netcup, 8 dedicated cores, 16 GB | about €41 | about €50 |
| Hetzner, 4 dedicated cores, 16 GB | about €86 | about €95 |
| OVH Game server, strong UDP attack protection | about €280 | about €290 |

- **Traffic is not the limit:** 200 players at a constant 8 KB/s, more than the measured fast Rifle, is about 4 TB a month. Hetzner includes about 20 TB.
- **Attacks can raise the cost:** the OVH option is for when someone targets the server.
- **TCP may make that option unnecessary.** A secure WebSocket can run behind a protection service such as Cloudflare, like a website; custom UDP usually costs more to protect. It only helps while the server's real address stays hidden, and it can add a little delay. **Not checked yet:** current prices and limits for games.
- 200 online at once is roughly 2,000 active players (rule of thumb).
- Start small, run the load test ([1.4](#p1-4)), then choose the size.

Sources: [TrackVPS: Hetzner prices](https://trackvps.com/hetzner-cloud-pricing), [netcup root servers](https://www.netcup.com/en/server/root-server), [OVH price change](https://blog.ovhcloud.com/en/posts/dedicated-servers-pricing-update-h2-2026/).

### Expected delay in the EU

One server in Germany covers the whole EU. Hetzner's EU locations are Nuremberg, Falkenstein and Helsinki; netcup also offers Amsterdam. Germany is more central, and Amsterdam would save western players only about 5 to 10 ms.

There and back from Germany. **Typical values from general knowledge, not measured:**

| Player in | Home internet | On 4G |
|---|---|---|
| Germany, Netherlands | 10-20 ms | 35-65 ms |
| France, UK, Poland | 15-30 ms | 40-75 ms |
| Italy, Sweden, Romania, Bulgaria | 25-40 ms | 45-90 ms |
| Spain, Ireland, Finland | 30-45 ms | 50-95 ms |
| Portugal, Greece | 40-55 ms | 60-105 ms |
| Cyprus, Canary Islands | 60-75 ms | 80-125 ms |

An order also waits 0 to 50 ms for the next tick. So a damage number appears about 85 to 155 ms after the tap for a player in Portugal on 4G. The own hero's walking is shown at once. Weak signal matters more than distance: it can add 100 to 500 ms for a moment.

### Test server at AWS

For **tests only** (idea, 2026-12-23): the phone test ([3.1](#p3-1)), real ping from several countries, and a rough load test ([1.4](#p1-4)). Region Frankfurt.

- A new account gets $100 in credits, and up to $100 more for trying some services. The free plan charges nothing unless it is upgraded. It ends after 6 months or when the credits are used up.
- Prices are from a third-party list seen on 2026-12-23. Check them at AWS.

| Server | For | Price | $100 lasts, running nonstop |
|---|---|---|---|
| t3.small, 2 GB | Phone and ping test | about $0.024 an hour | about 4 months |
| m7i-flex.large, 8 GB | 50 to 200 simulated players | about $0.115 an hour | about 1 month |

Both share processor time with others, so a load test there is only a rough guide. For the real game AWS is likely dearer, because outgoing traffic above a free allowance costs extra.

**Before any server is on the internet:** the admin page closed to the outside (it has no login), encryption on (HTTPS and `wss`; simplest with a domain name), the database private, only test accounts with new passwords, and the phone game able to connect to that address (not checked yet).

Sources: [AWS: credits](https://aws.amazon.com/pt/blogs/aws/aws-free-tier-update-new-customers-can-get-started-and-explore-aws-with-up-to-200-in-credits/), [AWS: free tier servers](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-free-tier-usage.html), [DevZero: Frankfurt prices](https://www.devzero.io/instances/aws/regions/eu-central-1).

### Diablo Immortal

No official technical description was found. What can be seen in the game is that it limits how many players meet: small dungeon groups, 8 against 8 Battlegrounds, and copies of zones.
