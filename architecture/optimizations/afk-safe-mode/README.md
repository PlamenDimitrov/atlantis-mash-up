# AFK safe mode: less traffic for heroes farming a spot

**Status: idea, written 2026-12-23 (user). Nothing is built.**

Players who fight by hand, face a boss or join an event get full updates. A hero left on Auto at a spot gets few, and the phone saves battery.

**Only the sending slows down.** The server still works out every hit, death and drop at full speed, so an AFK hero earns the same.

## Three levels

| Level | When | What the server sends |
|---|---|---|
| **Full** | the player touches the screen; a boss fight or event; another player attacks the hero | as today, up to 10 times a second |
| **Auto** | Auto is on, no touch for 1 minute, screen still shown | only monsters within about 10 tiles, about once a second |
| **Safe mode** | the player turns it on, or no touch for 5 minutes on Auto | one summary every 3 seconds: health, level and exp, gold, items, kills. No monsters, no other heroes |

In safe mode the phone shows a dark, simple screen with those numbers and stops drawing the 3D world. That saves the most battery.

## Back to full at once

- a touch;
- another player attacks the hero (once PvP exists);
- health below 30 %, or death;
- a boss appears or an event starts near the hero (or only a sound: the player's choice).

The server then sends one full picture of everything near.

## What it saves

Measured 2026-12-23 on this PC: one hero farming in Land City, 33 monsters in view.

| | Packets a second | MB an hour (with UDP and IP headers) |
|---|---|---|
| Today, fighting | 67 | 10.1 |
| Today, standing still | 58 | 8.5 |
| Safe mode (estimate: 100 bytes every 3 s) | 0.3 | 0.15 |

- About three quarters of the packets are `MobActor`: every monster in view is repeated each second even when nothing changed.
- Server processor load drops less than traffic, because the fight is still worked out.

## Order

1. **Join messages into one packet.** Today every message is a packet of its own, and its header (28 bytes) is bigger than the message. One packet per 100 ms gives about **4.4 MB an hour instead of 10, for everyone**, active players too.
2. **Move Auto to the server** (already the plan in `../../features/AUTO_FARMING.MD`). Today the phone picks the targets (`ServerAuto.cpp`), so it cannot do without the monster updates.
3. **The Auto level.**
4. **Safe mode** with its dark screen.

## Rules

- The server picks the level. The phone may ask for safe mode, but cannot use it to hide from an attack.
- What must arrive (death, drops, level up) is never skipped, only collected into the summary.
- Others see an AFK hero as usual.

## Open

- The times (1 and 5 minutes, 3 seconds) are first guesses. Measure battery on the slow test phone.
- Does Auto go on when the app is closed, and for how many hours?
