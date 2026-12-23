# Balancing the heroes: the simulated run

**Status: plan, 2026-12-23. Nothing here is built.** The plan is the user's.

## The plan

- Build **one map with all the quest line monsters** on it, and the events a player is expected to attend.
- **Every hero is simulated going through it**, with his most optimal build.
- We see how each hero performs: how fast he passes the quests and how fast he levels, on the standard farming path.
- With that we balance the characters. The goal is to **reduce the spell damage of some heroes** where the run shows it is too high.

## What we compare between heroes

- Time to each level milestone (the pace is in [leveling](../leveling/README.md)).
- Time to each quest step.
- How much of the damage comes from spells.
- Time to kill a boss (the goal is in [bosses](../bosses/README.md)).

## What we know from the code today

- The Rifle's grenade deals a fixed 5000 damage (`GRENADE_DAMAGE` in `World.java`), whatever his stats, and ignores armor. This is only test data: **all skills of every hero will be redesigned** (user, 2026-12-23), and the simulated run is for the new skills.
- Only Warrior and Medic have a quest line. Mage and Rifle have none.
- The [event log](../../events-log/README.md) already records kills, deaths, levels and quests of real players, so real play can be compared with the simulation.

## Open points

- Which map: Land City, or a separate test map.
- What the most optimal build of each hero is ([hero stats](../hero-stats/README.md)).
- Which events there are, and how many of them a player is expected to attend.
- How big a difference between heroes is acceptable.
- Whether the simulation runs on the real server rules or on its own.
