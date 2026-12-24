# Leveling: phase 1, level 1 to 700

**Status: plan, 2026-12-23. Nothing here is built.** The plan and the numbers are the user's.

## The plan

- Phase 1 is released with a **level cap of 700**. The next update unlocks more.
- Everything in phase 1 is balanced for 700, including the **Plus** monthly subscription: 10 % bonus exp and its other bonuses.

| Levels | Pace |
|---|---|
| 1 to 50 | 3 hours |
| 50 to 100 | 2 to 3 days |
| 100 to 150 | about 10 days |
| 150 to 200 | 15 days |
| 200 to 400 | at most 2 levels a day |
| 400 to 700, Plus and strong players | 1 level a day |
| 400 to 700, free players | 1.5 days a level |

- **The 2 levels a day are a maximum**, even if a player kills the strongest boss on the map without a break.
- The pace never drops to something like 6 days for one level.

The user wrote "free is 1.5 per day". It is noted here as one level every 1.5 days, because free is meant to be slower than Plus. **To be confirmed.**

## Farming maps

Two starting maps up to level 100, then one for every 100 levels: the list is in the [story](../../blueprint/story.md).

## What we know from the code today

- The highest level is 750 (raised from 400 for the last arena; `MAX_LEVEL` in `HeroStore.java`).
- Each level needs 1.2 times the exp of the one before, with a ceiling. This was not made for the pace above and needs a new exp table.
- Nothing limits how many levels a hero gains in a day.
- The `MobSpot` message holds monster levels up to 255 only.
- Monsters go up to level 50.

## Open points

- How the daily maximum works, and whether it is the same for free and Plus.
- The other bonuses of Plus.
