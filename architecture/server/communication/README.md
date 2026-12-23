# Communication (phone and server)

**Status: TCP only is decided (2026-12-23), UDP will be removed. Today both still work, on this PC only.** Details marked "proposed" are starting points to test. Server stack: [../../server/README.md](../../../server/README.md).

## Decision

- **TCP is the only connection** for the game world: a secure WebSocket on port 443, the same port as login, because almost every network allows it.
- **UDP will be dropped**, after a phone test on mobile data. Reasons, test and steps: [optimizations v2, phase 3](../../optimizations-v2/DETAILS.md#phase-3-tcp-only-joined-messages).
- **Game rules never know which connection is used.** Keep that split.

Until UDP is removed, everything below about UDP, KCP and choosing the connection describes the **old plan and today's code**. Do not build new UDP parts (KCP, encryption).

## The difference

| | TCP | UDP |
|---|---|---|
| Checks for lost data | Yes, automatically, for everything | No. We add it, only where needed |
| When a packet is lost | Everything after it waits for the resend: a short freeze, then a jump | Later packets are used at once |
| Order | Always kept | Not kept; we number messages |
| Encryption | Built in (TLS) | Ours to add, with a standard method |

UDP feels faster on a bad signal because it does **not** wait. On a good signal the two feel about the same.

## Two kinds of message

| Kind | Examples | Over UDP | Over TCP |
|---|---|---|---|
| **Replaceable** | Position, health | Sent once; if lost, the next one has the newer value | Arrives, maybe late; old waiting ones are dropped before sending |
| **Must arrive** | Death, pickup, skill cast, level up | Resent until confirmed (KCP) | Automatic |

## Rules

1. **Same messages on both.** One message format; only the delivery differs.
2. **Replaceable messages carry the full value**: "health is 340", never "lost 20 health".
3. **Replaceable messages are numbered.** An older one that arrives late is ignored.
4. **Every player order has a number** and counts once, even if it arrives twice or the connection changes in between.
5. **Game messages stay under about 1,200 bytes** so they fit one UDP packet. Bigger content, such as the full picture after joining, is split into parts.
6. **A player is a session id, not an address or a connection.** Only one connection per session is active; a new one replaces the old one.
7. **The game loop never waits for the network.**

## Message format (decided: our own)

- **Our own compact binary format, generated from one definition file.** A script writes the Java and the Unreal C++ code. Generated code is never edited by hand.
- A test checks that both sides read the same example bytes the same way.
- Expected size: about 7 bytes for "player walks from this tile, 5 steps", against about 14-16 with Protobuf (estimate).

### Versions: one only

- The phone sends its message version when it connects. **If it is not the server's version, it is dropped** with a clear "please update" message.
- That first version check never changes its own layout, so every old app can still be told to update.
- The version goes up only when messages change or old apps can no longer play correctly, not with every app release.
- Release order: the new app is available in the store first, then the server switches.

### Bad data

| What arrives | What the server does |
|---|---|
| UDP packet that fails the encryption check | **Ignore it.** Anyone can fake a sender address, so dropping the player would let others kick them |
| Genuine packet from the player that cannot be read (wrong length, unknown type, value out of range) | **Drop the player** and log it |
| Readable order that is not allowed right now (blocked tile, target already dead, cooldown) | **Refuse and correct.** Normal with delay, not cheating |
| Far too many orders | Ignore the extra ones; drop if it continues |

A dropped player can reconnect. Repeated drops are logged and slowed down, not banned automatically, because a bug of ours looks the same.

## Choosing the connection (proposed)

1. Log in over HTTPS. The phone gets a short-lived key and the server addresses.
2. Try UDP. If there is no answer in about 2 seconds, connect over TCP.
3. Remember what worked on this network and try it first next time.
4. If UDP stops working during play, switch to TCP. This is an ordinary reconnect: same session, one full picture, then normal updates.
5. Try UDP again when the network changes or at the next login, not during a fight.

## Catching up

| Situation | What the phone does |
|---|---|
| 1-2 tiles behind | Walks a little faster until it is level |
| Far behind | Jumps to the right tile |
| Old hit effects and damage numbers | Skipped |
| Connection lost | Reconnects and gets one full picture. The hero stays in the world 10-30 seconds |

## How it is built

```
UDP  (Netty: numbering, KCP, encryption) --+
                                           +--> session --> map input queue --> game rules
TCP  (WebSocket over TLS) -----------------+
```

Both sides offer the rest of the game the same three things: send replaceable, send must-arrive, receive. The Unreal client has the same split.

**Build order (decided): both in parallel, from the first version.** A network feature is done only when it works on both. At run time UDP is tried first.

## What supporting both costs

- **Small:** the TCP part itself, because TLS and resending are built in.
- **Real:** every network test is run twice, and switching during play must be tested.
- **No change:** game rules, bots, database, message format, hosting (the same two open ports).

## Tests

- Both connections with lost packets, delay and a full cut.
- UDP blocked from the start, and blocked during play.
- Wi-Fi to mobile data during a fight: no logout, no order counted twice.

## Open points

- Where the definition file and its script live, and what the file looks like.
- KCP library for Java and for Unreal on Android.
- Exact times (2 seconds, 10-30 seconds), after tests on a real phone.

## What is built

- Messages: `server/protocol/messages.json`, turned into Java and C++ by `server/protocol/generate.py`.
- Login: `POST /game/api/login` returns a session key. UDP: port 8096, each packet starts with that key. TCP: `ws://127.0.0.1:8095/game/ws`.
- UDP first, TCP after 2 seconds without an answer, or after 5 seconds of silence during play.
- Instead of KCP, the one order that matters (`Move`) is numbered and resent until the server's state names its number.
- Other heroes: every hero stands in the world, played or not. A player gets one numbered `Actor` message (14 bytes, with the gait since version 3; `State` carries the player's own gait since version 4; gait 2 is swimming) per hero within 32 tiles on the same map, when it changes (at most 10 per second) and once a second otherwise. The client forgets a hero after 3 seconds of silence.
- **Not built:** encryption, TLS, KCP, a test that compares example bytes on both sides. **The server listens on 127.0.0.1 only, and must stay so until UDP packets are encrypted.**
