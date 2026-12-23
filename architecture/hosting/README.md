# Hosting

**Status: decided, not built.** There is no server code and no rented server yet. The server stack is in [../../server/README.md](../../server/README.md).

> **Changed by the user on 2026-12-23: the game will use TCP only and UDP will be dropped.** So port 443 will be the only game port. The UDP lines below are the older plan. See [optimizations v2, phase 3](../optimizations-v2/DETAILS.md#phase-3-tcp-only-joined-messages).

## Decision

For the first ~300 players: **one VPS running the Java server and PostgreSQL together, with database backups stored somewhere else.**

```
phones -- UDP (game) ------> +---------------- VPS ----------------+
phones -- 443 (login, TCP) > | Java server  <-- local --> PostgreSQL |
                             +-------------------------------------+
                                              |
                                   encrypted backups
                                              v
                                 storage at another provider
```

**Why:** it is cheap and simple to run, the database is next to the game, and 300 players do not need more. The price is one point of failure: if the VPS is down, the game is down.

## Rules

1. **Only two things are open to everyone:** one UDP port for the game and 443 for HTTPS login and the TCP fallback. Remote login (SSH) uses keys only, no passwords.
2. **PostgreSQL is never reachable from the internet.**
3. **Backups leave the VPS**, encrypted, to another provider or at least another account. A copy on the same VPS is not a backup.
4. **A backup counts only after a test restore.** Test before launch, then regularly.
5. **Passwords and keys are never in git.**
6. **Java and PostgreSQL get fixed memory limits**, so one cannot starve the other.
7. **Nothing is tied to one provider.** Moving means: new VPS, restore the backup, point the address to it.

## Backups (proposed)

| What | How often | Keep |
|---|---|---|
| Full database copy | Daily | 14 days |
| PostgreSQL change log (WAL), sent continuously | Every few minutes at most | 14 days |

With the daily copy alone, a dead VPS could cost a full day of items and progress. With the change log it is minutes.

## Choosing the provider

- UDP allowed, with UDP attack protection
- Region close to the players
- Enough outgoing traffic included
- Dedicated CPU cores preferred: the game loop suffers when a shared core is busy

Web-only hosting (Cloud Run, Heroku and similar) and ordinary HTTP load balancers do not carry our UDP game traffic.

## When to grow

| Sign | Next step |
|---|---|
| Database work slows the game loop | Move PostgreSQL to its own server |
| Game loop goes over its time goal (99% of ticks under 10 ms) | Find the cause first, then a faster CPU |
| More players than one server holds | Second game server; login tells the phone which one to use |

## Open points

- Provider, region and server size. Pick the size after the 300-client load test.
- A separate small test server before launch.
