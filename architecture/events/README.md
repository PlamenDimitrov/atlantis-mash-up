# Event log: balance data and cheat detection

Built 2026-12-20 (`V33`, `EventLog.java`). Proposed pieces are marked.

## What is written

Table `game_event`, one row per thing a hero does: time, hero, kind, `auto` (the hero was in auto mode), map, hero level and three numbers `a`, `b`, `c` whose meaning depends on the kind:

| kind | a | b | c |
|---|---|---|---|
| `KILL` | monster id | exp it gave | hero health % after the kill |
| `DEATH` | id of the monster kind that killed it | | |
| `LEVEL` | new level | | |
| `QUEST_TAKE`, `QUEST_DONE` | quest step | | |
| `RARE` | item id of the rare drop | | |
| `RECYCLE` | gold paid | | |
| `AUTO_ON`, `AUTO_OFF` | quest step | | |
| `LOGIN`, `LOGOUT` | | | |

The world loop only queues a row; a separate thread writes batches every 2 s (at most 50,000 queued, then rows are dropped rather than slowing the game). The game never reads the table.

## Balance

Two views answer the first questions: `balance_kills` (per monster kind and hero level: kills, average health left, exp) and `balance_deaths`. Health left after a kill tells how hard a camp is for a level; deaths per monster say where it is too hard; kills per hour (count by `at`) with `auto` true or false gives exp per hour for AFK and active play.

**Proposed: into the workbench.** The workbench (`arpg-design-workbench/`) is SQLite and holds the reference games. A small export script (`server/tools/export_events.py`, not written) reads `balance_kills`, `balance_deaths` and hourly aggregates from Postgres and writes them into the workbench's own-game rows (game 10) as notes and numbers, next to the reference games' figures. Aggregates only, no hero ids. Run it by hand or nightly.

## Cheat detection (proposed, what the log already allows)

The server decides everything, so cheats show up as impossible numbers, not as hacked values. From the log, reports to write as SQL:
- kills per minute above what the hero's damage allows (`KILL` rows with the monster's health and the hero's damage);
- the same hero killing for 20+ hours a day (`KILL` spread over the clock), or AFK numbers with `auto` false;
- levels or quests done faster than the minimum possible (`LEVEL`, `QUEST_DONE` against the exp each camp gives);
- many `RARE` rows for one hero compared with the drop chance;
- logins from one account on several heroes at the same time.

Still to log for fraud: refused moves and snap-backs (`World` already counts `snapBudget`), refused attacks out of range, packets from unknown sessions, login failures per address. Add them as new kinds when the reports need them.

## Privacy and size

Rows hold hero ids only, no names, addresses or passwords. A busy hero writes a few thousand rows a day; keep 90 days of rows, then keep only the aggregates (a cleanup job, not written).
