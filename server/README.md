# Server

Backend for Atlantis MashUp. The development server runs on this PC and supports multiplayer over UDP with TCP fallback.

> **Changed by the user on 2026-12-23: the game will use TCP only and UDP will be dropped.** What this page says about UDP and KCP is the older plan and today's code. See [optimizations v2, phase 3](../architecture/optimizations-v2/DETAILS.md#phase-3-tcp-only-joined-messages).

## Test from Unreal

Start `start-backend.bat`, open the Unreal project, and press Play. In **Debug menu → Client**, sign in with an account from the admin page and select a character to enter the world. The client screen keeps the password out of saved settings. To connect Unreal to a different local server port, launch it with `-AtlantisPort=<port>`.

The minimap’s **Destinations** list travels to each map’s arrival point. Talk to Commander Kaelen near the Land City arrival point. Vault keepers in Land City and Water City I can move backpack items into the character’s 80-slot vault and return them at either city.

Heroes in the world are held in memory and written to the database when they leave and every 30 seconds.

## Run it (development)

Docker Desktop must be running.

1. `start-backend.bat`: builds and starts the database and the Java server in Docker, http://127.0.0.1:8095. They keep running after the window closes. Run it again after changing server code. Log: `docker logs -f atlantis_backend`; stop: `docker compose stop` in this folder.
2. `start-admin-ui.bat` (or `sh admin-ui/start.sh` in Git Bash): admin page, **http://127.0.0.1:4215**

| Folder | What |
|---|---|
| `backend/` | Java 25, Spring Boot 4.2, Gradle. Database changes are Flyway files in `src/main/resources/db/migration/`; never edit one that has already run, add the next |
| `admin-ui/` | Angular 22 on Node 24 LTS. The start script picks Node 24 itself; for other commands in this folder run `nvm use 24.22.3` first (this switches Node for the whole PC; `nvm use 22.14.0` switches back) |
| `compose.yaml` | PostgreSQL 17 (port 5440, data kept in the volume `atlantis_db`) and the server (`backend/Dockerfile`, heap limited to 256 MB), both restarted by Docker |

**The admin page has no login.** It answers only on this PC. It must get a login before it is ever put on a rented server.

Login, server select and hero rules: [architecture/accounts](../architecture/server/accounts/README.md).

**Decided:** Java with Spring Boot, **TCP only** for game traffic (secure WebSocket; UDP will be removed), strictly server authoritative.
**Proposed (to confirm):** everything else on this page.

## Short answers

| Question | Answer |
|---|---|
| Can Java + Spring Boot hold ~300 players? | Yes, comfortably. The connections are not the problem; a crowd in one place is. |
| Do we need WebFlux / reactive? | No. |
| Do we need async? | Only around the edges: network and database. The game itself runs in plain, single-threaded code per map. |
| What decides if it lags? | How we send updates in a crowd, not Java against C#. |

## Why 300 players is fine

- 300 connections is a small number for Java, over UDP or WebSocket.
- The hard case is all 300 on one screen: every player must hear about every other, 300 x 300 = 90,000 pairs.

| All 300 in one view, each doing 2 things per second | Messages the server sends |
|---|---|
| One message per event to every viewer | 180,000 per second |
| One combined message per player, 10 times per second | 3,000 per second |

Movement at our target of 10-25 bytes per second per mover per viewer would be about 0.9-2.3 MB/s for the whole server in that worst case. Combat comes on top. These are calculations, not measurements.

## Network: UDP

| Traffic | Goes over |
|---|---|
| Login, account, shop, admin | HTTPS, Spring Boot (MVC with virtual threads, no WebFlux) |
| Everything in the game world | UDP, Netty, in the same Java program |

- **Two kinds of message.** Replaceable (position, health): sent once, always the full value, only the newest counts. Must arrive (death, pickup, skill cast, level up): numbered and resent until confirmed.
- KCP covers only the second kind, because it delivers everything in order. Replaceable messages go as plain UDP beside it.
- **Orders are numbered**, so an order received twice counts once.
- **Packets stay under about 1,200 bytes.** Bigger updates are split into packets that each make sense alone.
- **Security is our job** (WebSocket would have had it built in). Login over HTTPS gives the phone a short-lived key; every UDP packet is encrypted and checked with it using a standard method (AES-GCM or ChaCha20-Poly1305). Never invent our own. Unknown senders get no large reply.
- **A player is known by a session id, not by address**, so switching from Wi-Fi to mobile data does not log them out.
- **Reconnect** sends one full picture, then normal updates.
- **TCP fallback** (secure WebSocket on port 443) for networks that block UDP. Rules for both: [architecture/communication](../architecture/server/communication/README.md).

Virtual threads are for waiting (HTTP, database). Oracle's guide says they do not run code faster and are not meant for long CPU work, so **the map loop gets a normal thread**. Netty has its own network threads.

## Proposed design

```
phone -- UDP (Netty) --> check message --> map's input queue
                                              |
                               map loop (one thread per map)
                               inputs -> rules -> bots and monsters
                                    |                  |
                    one combined message       save queue -> PostgreSQL
                    per player per send
```

1. **One thread owns a map.** No locks, and two players can never pick up the same item.
2. **Fixed tick.** Start with 20 ticks per second and a send every second tick (10 per second). Both are settings.
3. **Players only hear about what is near them** (map split into cells).
4. **The loop never waits** for the network or the database. If a client falls behind, old position updates are dropped and it gets a fresh picture.
5. **Items and money are saved in a database transaction before the player is told it worked.** Position and health are saved now and then.
6. **Spring stays at the edges:** start-up, login, admin. No Spring, database or logging per event inside the map loop.

## Proposed stack

| Part | Choice |
|---|---|
| Java | 25 LTS (Eclipse Temurin), installed at `C:\Program Files\Java\jdk-25`. `JAVA_HOME` points to it, but plain `java` on this PC is still 21, so the server build names Java 25 itself |
| Spring Boot | 4.2 (4.2.0 is the newest release on Maven Central, December 2026); 4.1.3 if a library does not support it yet |
| Game network | Netty (UDP), with KCP for messages that must arrive. Library to confirm |
| TCP fallback | Secure WebSocket (Spring raw handler, binary messages) on port 443 |
| Login and admin | Spring Boot MVC over HTTPS |
| Message format | **Decided:** our own binary format, generated from one definition file |
| Database | PostgreSQL, Flyway for schema changes, jOOQ or plain JDBC. No Hibernate in game code |
| Redis, Kafka, microservices | Not now. One server program is enough for 300 players |
| Garbage collector | ZGC, built for very short pauses. Compare with the default in the load test |

## Bots

- **Bots run inside the server as normal players without a socket.** They give the same orders through the same queue and obey the same rules, so they cost CPU but almost no traffic.
- Spread their decisions over ticks (a few times per second each, not every tick).
- **A separate load-test program** connects 300 fake clients over real UDP, with lost and late packets simulated. In-server bots do not test the network.

## What OpenMU shows (C#, read for ideas only, no code copied)

Read from its source on 17 December 2026.

- **Take:** the map is split into cells and players observe only nearby cells; a walk is sent as a short path (16 steps at most), not as positions; game rules are separate from network code.
- **Do differently:** it tells each observer about each event as it happens, runs a separate task per walking character, and protects shared state with async locks. It needs async because of that design. One thread per map with combined messages needs neither the locks nor the async code in the rules.
- Its README makes no speed claim and I found no player-count test, so it is not proof of how many players C# or Java can hold.

## Java or C#?

Earlier research (`research/tech-stack`) preferred C# mainly because the client was going to be Godot with C#. The client is now Unreal, so that reason is gone. Java is a sound choice.

## Open decisions

1. **Unreal side.** UDP sockets are used from C++, so the Blueprint project needs a small C++ part or a plugin, including KCP and encryption, that also builds for Android.
2. **Maps per server:** is 300 the total over all maps, or 300 on one map?
3. **Hosting provider and region.** The setup itself is decided: one VPS with Java and PostgreSQL, backups elsewhere. See [architecture/hosting](../architecture/hosting/README.md).

## First steps

**Decided: UDP and TCP are built in parallel, from the first version.** UDP is the one that runs first; TCP takes over when UDP does not get through.

1. Map loop with movement only, using the rules in `architecture/game-mechanics/movement/`, and **both connections** behind one shared send/receive split (`architecture/server/communication/`).
2. Load test over both: 300 fake clients on one screen, also with lost and late packets on UDP. **Goal: 99% of ticks under 10 ms.** This settles the performance question with a number.
3. Connect Unreal: UDP first, automatic fallback to TCP. See two players move, one on each connection.
4. Login and database, then bots, then combat.

Until login exists (step 4), the server runs only on the local network with test keys.

## Sources

- [Oracle: virtual threads, Java 25](https://docs.oracle.com/en/java/javase/25/core/virtual-threads.html)
- [Spring: when to use MVC or WebFlux](https://docs.spring.io/spring-framework/reference/web/webflux/new-framework.html)
- [Spring Boot 4.1 system requirements](https://docs.spring.io/spring-boot/4.1/system-requirements.html)
- [OpenMU source](https://github.com/MUnique/OpenMU)

The UDP, KCP and hosting notes are general knowledge, not checked against sources yet.

No published test matches our case (300 players in one crowd on a Java server), so the first load test matters.
