# Bosses: slow enough to fight over

**Status: plan, 2026-12-23. The 40 seconds are not built; boss spells are (see "Spells and debuffs" in `../mobs/README.md`).** The plan and the numbers are the user's.

## The plan

- Bosses die **slowly**. Average time: **about 40 seconds for strong players**.
- Why: the boss is at 50 %, somebody comes and kills you (PK). You can revive and come back, and he could not kill the boss that fast and go away.

## What we know from the code today

- A killed hero comes back at once at the map's spawn point with full health, and has to walk back.
- The last hit takes the exp, the drop and the quest kill. Damage done before does not count.
- A boss does not heal by itself.
- Players cannot attack each other yet: PvP is not built.
- The Rifle's grenade deals a fixed 5000 damage, which is only test data; all skills will be redesigned.

## Open points

- Whether the 40 seconds are for one strong player or for a group, and what happens when many attack together.
- Whether the way back from the spawn point is short enough, or bosses need a revive place nearby.
- Who gets the reward when two sides fought the boss.
- The PvP rules.
- The health of each boss, to be set from the simulated run.
