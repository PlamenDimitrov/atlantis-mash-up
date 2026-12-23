# Optimizations v2: main plan

**Status: plan, 2026-12-23. Nothing here is built.** The server is **not** changed until the user says to start.

This is the task list. Why and how is explained for every point in [DETAILS.md](DETAILS.md), under the same number.

**Goal:** many more players on a small server and on weak phone connections, with the same feeling in a fight, and every step proven by numbers.

## How to work with this list

1. Start only when the user asks. Take one phase at a time, in order.
2. Read the point in `DETAILS.md` and check that "Today" is still true.
3. Make a test run before and after each phase, and add both to [Results](#results).
4. Tick a point `[x]` with the date when it works in a running build. `[ ]` means not done.
5. **ASK** means: get the user's decision first.

## Overview

| Phase | What | Changes | Main gain |
|---|---|---|---|
| 1 | Measure | Server, admin page | Every later change can be compared |
| 2 | Database in batches | Server | Far fewer database operations per kill |
| 3 | TCP only, joined messages | Server, client, gateway | Nothing gets lost, encryption is standard, clearly less traffic |
| 4 | Fewer updates | Server and client | Less traffic when little happens |
| 5 | Grouped hits | Server and client | Big fights with fast attackers |
| 6 | Network speed modes | Server, admin page, client | Pace fits the connection and the load |
| 7 | Attack pace | Server and client | Balance, readable fights |
| 8 | Gates | Server and client | Space to farm, no overcrowded map |
| 9 | Processor | Server | More players per core |
| 10 | Fog of war | Server and client | Free camera, nothing far away is sent or drawn |

If the measurements show another order, follow the measurements.

## Phase 1: Measure

- [ ] **1.1** Count packets, bytes, tick time and database work in the server ([details](DETAILS.md#p1-1))
- [ ] **1.2** Show them in a performance view on the admin Network tab ([details](DETAILS.md#p1-2))
- [ ] **1.3** Named test runs that are saved and can be compared ([details](DETAILS.md#p1-3))
- [ ] **1.4** 50, then 200 simulated players ([details](DETAILS.md#p1-4))
- [ ] **1.5** Record the baseline with the new counters ([details](DETAILS.md#p1-5))

## Phase 2: Database in batches

- [ ] **2.1** Health, position, experience and quest progress in memory, saved every 5 seconds ([details](DETAILS.md#p2-1))
- [ ] **2.2** The same for gold from monsters ([details](DETAILS.md#p2-2))
- [ ] **2.3** Save a hero before anything reads or spends its values ([details](DETAILS.md#p2-3))
- [ ] **2.4** Event log as one batch insert ([details](DETAILS.md#p2-4))
- [ ] **2.5** Crash test: nothing lost beyond 5 seconds, no item doubled ([details](DETAILS.md#p2-5))

Release 2.1, 2.2 and 2.3 together: without 2.3, old values can come back.

## Phase 3: TCP only, joined messages

**Decided (user, 2026-12-23): drop UDP and use TCP only.** UDP is removed after the phone test in 3.1.

- [ ] **3.1** Phone test: TCP against UDP on mobile data. **The user judges the feeling** ([details](DETAILS.md#p3-1))
- [ ] **3.2** Joined format: several messages in one, up to 1,200 bytes ([details](DETAILS.md#p3-2))
- [ ] **3.3** One outbox per player, where newer values replace waiting ones ([details](DETAILS.md#p3-3))
- [ ] **3.4** The client reads several messages at once ([details](DETAILS.md#p3-4))
- [ ] **3.5** TCP set up for a game: no built-in delay, small send buffers, encryption, dead connections noticed, reconnect ([details](DETAILS.md#p3-5))
- [ ] **3.6** Remove UDP from the server, client and gateway ([details](DETAILS.md#p3-6))
- [ ] **3.7** Measure ([details](DETAILS.md#p3-7))

## Phase 4: Fewer updates

- [ ] **4.1** Do not send a monster's health twice per hit ([details](DETAILS.md#p4-1))
- [ ] **4.2** Send plans, not every step ([details](DETAILS.md#p4-2))
- [ ] **4.3** Send "enters view" and "leaves view" instead of the full repeat each second ([details](DETAILS.md#p4-3))
- [ ] **4.4** Limit other players' hits to the nearest ([details](DETAILS.md#p4-4))
- [ ] **4.5** Measure ([details](DETAILS.md#p4-5))

## Phase 5: Grouped hits

- [ ] **5.1** Sort messages: at once, or may wait ([details](DETAILS.md#p5-1))
- [ ] **5.2** Group message for other players' hits, 4 times a second ([details](DETAILS.md#p5-2))
- [ ] **5.3** The client plays a group spread over 250 ms, not in one frame ([details](DETAILS.md#p5-3))
- [ ] **5.4** Right order with deaths ([details](DETAILS.md#p5-4))
- [ ] **5.5** Measure the trade-off: traffic saved against later hits, for several waiting times. The user looks at it in the game ([details](DETAILS.md#p5-5))

Joining (phase 3) comes first. Decide the attack speed cap (7.1) before this phase: with a cap of 400, grouping may save too little to be worth it.

## Phase 6: Network speed modes

The server keeps calculating 20 times a second. Only the sending changes: **Fast** 20, **Normal** 10, **Low** 5 packets a second.

- [ ] **6.1** A sending pace per player ([details](DETAILS.md#p6-1))
- [ ] **6.2** Set the mode on the admin page, for the server or for one hero ([details](DETAILS.md#p6-2))
- [ ] **6.3** Metrics per mode, and one test run in each ([details](DETAILS.md#p6-3))
- [ ] **6.4** Automatic mode from connection, crowd and server load ([details](DETAILS.md#p6-4))
- [ ] **6.5** Connect the AFK safe mode ([details](DETAILS.md#p6-5))

6.1 to 6.3 need only phases 1 and 3. They can be done earlier, to compare the modes sooner.

## Phase 7: Attack pace

- [ ] **7.1** **ASK** Highest attack speed ([details](DETAILS.md#p7-1))
- [ ] **7.2** **ASK** Attacking while moving ([details](DETAILS.md#p7-2))

## Phase 8: Gates

- [ ] **8.1** **ASK** Decide the open questions about bosses and choosing a gate ([details](DETAILS.md#p8-1))
- [ ] **8.2** Map and gate everywhere, with one gate per map ([details](DETAILS.md#p8-2))
- [ ] **8.3** Opening and closing gates ([details](DETAILS.md#p8-3))
- [ ] **8.4** Joining and switching ([details](DETAILS.md#p8-4))
- [ ] **8.5** Boss rules ([details](DETAILS.md#p8-5))

## Phase 9: Processor

- [ ] **9.1** Grid of 8 × 8 tile cells ([details](DETAILS.md#p9-1))
- [ ] **9.2** Monsters think only near players ([details](DETAILS.md#p9-2))
- [ ] **9.3** Reload one changed hero, not all every 2 seconds ([details](DETAILS.md#p9-3))
- [ ] **9.4** One loop per gate, only if needed ([details](DETAILS.md#p9-4))

## Phase 10: Fog of war

Clear view around the hero, a tinted fog beyond it. The player may turn the camera freely, but monsters in the fog are neither shown nor sent. This can be built right after 4.3.

- [ ] **10.1** View circle: what is clear, sent as a reserve, and removed. Global settings on the admin page ([details](DETAILS.md#p10-1))
- [ ] **10.2** The server sends only what is inside the circle ([details](DETAILS.md#p10-2))
- [ ] **10.3** The client hides the reserve and fades things in and out ([details](DETAILS.md#p10-3))
- [ ] **10.4** The tinted fog on the ground, cheap enough for a slow phone ([details](DETAILS.md#p10-4))
- [ ] **10.5** Exceptions: bosses, party, long-range attacks ([details](DETAILS.md#p10-5))
- [ ] **10.6** Measure, and the user looks at it in the game ([details](DETAILS.md#p10-6))

## Results

Add a row per test run, newest last. Compare only runs with the same hero, place and attack speed.

| Date | Change | Test | Mode | Packets/s | MB/hour | Database operations/s | Tick time 99 % |
|---|---|---|---|---|---|---|---|
| 2026-12-23 | Before any change | Rifle, WaterCity, attack speed about 2,090 | none yet | 71.5 | 11.9 | 24 | not measured |
| 2026-12-23 | Before any change | Rifle, WaterCity, attack speed 100 | none yet | 39.3 | 6.0 | 7 | not measured |

Packets and traffic are from the server to one player. Each row is one minute. Both rows above were measured over **UDP**; repeat them over TCP before comparing later runs ([1.5](DETAILS.md#p1-5)).

## Open questions (for the user)

Left open on purpose (user, 2026-12-23): each one is decided when its point is built. Ask then, not before.

- 3.1: does TCP feel good enough on mobile data?
- 7.1: is 400 a good highest attack speed?
- 7.2: how much slower is a hero while attacking on the move?
- 8.1: a daily limit on boss rewards, and how many kills?
- 8.1: may players choose their gate?
- 10.1: is a clear view of 16 tiles right? (a global setting on the server, so easy to try)
- 10.1: do walls and cliffs block the view, or is it a simple circle?
- 10.5: may a boss be seen through the fog?

## Related

- [Hosting for 200 players online: options and prices](DETAILS.md#hosting-for-200-players-online)
- [Expected delay in the EU](DETAILS.md#expected-delay-in-the-eu)
- [Test server at AWS](DETAILS.md#test-server-at-aws)
- [Real-time optimizations](../optimizations/real-time-optimizations/README.md): how the game hides delay
- [AFK safe mode](../optimizations/afk-safe-mode/README.md)
- [Communication](../server/communication/README.md): message rules
- [Hosting](../hosting/README.md): the decided setup

## What is built

Nothing from this plan. Already in place: the game loop on its own thread, database and network calls outside it, monsters standing still on maps without players, and the event log on a separate thread.
