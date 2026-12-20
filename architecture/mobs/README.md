# Mobs (monsters) of Land City

Built 2026-12-19. **Built:** 12 models, skeletons, animations, imported into Unreal, a parade level, and (2026-12-19) server spawns, a simple
AI, combat, gold, experience, and the admin Mobs and Map pages. **Not built:** tier-specific loot, monster skills, hero attack animation, a real health bar
(the client draws name and health with debug text), the hot-cell grid, flow fields (see `server-authoritative/MONSTERS_SPAWM_README.md`).

## Standard map encounters (planned)

| Tier | Spawn and fight | Reward role |
|---|---|---|
| **Mob** | Many per spot, frequent respawns. Supports long AFK farming sessions. | Best XP per hour, modest coins, basic drops. |
| **Elite** | One or two per spot. Target **40–50 seconds** per kill. | More XP per hour than bosses. More coins per kill than mobs. Drops a subset of boss loot, including selected gems or materials. |
| **Boss** | A distinct encounter. Target **1–2 minutes** per kill. | Lowest XP per hour, highest coins per kill, and the full boss loot pool, including boss-exclusive rewards. |

Elite loot starts with roughly **30% of the boss loot pool by item type**. Each eligible item has its own drop chance. Over a typical farming route, killing multiple elites should earn slightly more coins per hour than farming bosses. Tune XP and coins using time spent fighting, travelling, and waiting for respawns. Kill times are starting targets at the intended gear level.

## Roster (4 regions, 3 mobs each)

| Region | Mobs | Skeleton |
|---|---|---|
| Cyclopean Mountains (NW) | Rock Troll, Stone Golem, Mountain Ogre | Manny |
| Mount Volcanus (NE) | Cyclops, Chimera, Nemean Hound | Manny / Quadruped |
| Minotaur Labyrinth (SW) | Minotaur, Bull Fighter, Labyrinth Guard | Manny |
| Dryad Woodlands (S) | Dryad, Faun, Treant | Manny |

All names come from public-domain mythology. 10 are two-legged (Manny's skeleton, `SK_Mannequin`); only the Chimera and the
Nemean Hound are four-legged (`SK_Quadruped`, one shared rig, the Chimera is scaled 1.35 in the game).

## Pipeline (scripts in `game/unreal_export/`, output in `game/characters/mobs/`)

1. `build_mobs.py` (10 two-legged) and `build_beasts.py` (2 four-legged) build mesh, rig, 3 LODs, one palette texture. Shared helpers: `mobs_common.py`. Do not hand-edit the FBX.
2. `mob_clips.py` + `build_mob_anims.py`: animation clips as pure functions, baked to FBX. Two-legged: `AN_Mob_Attack/Hit/Death` (idle, walk, run come from Manny's own clips). Four-legged: `AN_Beast_Idle/Walk/Run/Attack/Hit/Death`.
3. `import_mobs.py` (editor open, Play stopped): imports to `/Game/Characters/Mobs/<Name>/`, animations to `/Game/Characters/Mobs/Anims` and `/Beasts/Anims`.
4. `build_level_mobparade.py` builds `/Game/Maps/L_MobParade`: all 12 idling, to look at them.
5. Previews: `preview_mobs.py` (front/side), `preview_mob_poses.py` (poses of a clip), `mobs_sheet.py`, `pose_sheet.py`.

## Budgets

LOD0 about 800 to 6,400 triangles, LOD1 about 45%, LOD2 at most about 700 (the crowd rule). One material per mob, nearest-filtered palette, glow = palette alpha 255.

## Not yet checked

Screen-size thresholds and cull distance, the look in Play, the pose quality of the clips beyond a few preview frames, the Stone Golem (only about 800 triangles, deliberately blocky).

## Combat and spawns (built 2026-12-19, server `World.java`, migration `V9__combat_and_mobs.sql`)

Everything is decided on the server; the client only shows it. Protocol version 8: client `Attack(targetId)`; server `MobActor`
(a monster in view, sent on change and once a second) and `Damage` (a hit or a miss, with the target's health percent).

**Hero stats (columns of `hero`, per hero):** 1500 health (`V10`), damage range 30 to 40, hit chance 85 %, armor 20, attack speed 45. One attack takes
`2000 / (1 + speed / 100)` ms (45 gives about 1380 ms). Attack range in tiles by class: rifle 7, mage 7, medic 5, warrior 2.
**Damage** = a roll in the range x `100 / (100 + armor of the target)`, at least 1. A miss deals nothing.

**Mobs (table `mob`, one spawn area each):** level, health, armor, damage range, hit chance, attack interval, map, centre tile,
radius, count, respawn seconds. The numbers are first guesses ("random for now"). Health is far above a hero's damage, so a mob
takes 15 to 70 hits.

**Timers (from the research in this folder's sibling document):**
- one world loop at 20 Hz (50 ms); movement advances every tick;
- a monster *thinks* 5 times a second (every 4th tick, spread by id);
- a map with no player on it is not stepped at all (the simple version of "no observer, no AI"; per-cell activity is still to do);
- respawns use one priority queue ordered by time, not a task per monster (30 to 90 s per mob, plus up to 10 % random);
- a dead monster is still told about for 3 s so the client can play its death clip.

**AI:** sees a hero within 8 tiles (not in a safe zone), chases at 3.5 tiles per second, strikes from 1 tile, gives up 12 tiles
beyond its aggro range or 20 tiles from its spawn, then walks home. Idle: wanders within 4 tiles. A hero killed returns to the map's
spawn point with full health. A hero out of combat for 5 s heals 2 % of its maximum per second. Health is saved to the database.

**Client:** `Mobs.cpp` spawns an actor per reported monster (capsule for clicks, skeletal mesh, idle, walk, attack, death clips).
Clicking a monster sends `Attack`; the hero walks into range and the server swings. Clicking the ground cancels. Damage numbers and
names are drawn by `CombatOverlay.cpp`: a tiny name over a health bar on each monster, a green ring under the cursor (thicker on the focused one), the focused monster's name and health near the top of the screen, the hero's health bar and damage numbers.

**Admin page:** Mobs (thumbnail, name, level, spawn, health, armor, damage, alive count) and Map (walk-map ground, heroes,
bots, monsters live; pick an online hero and click to teleport it). The server reads the `mob` table once at start, so edit the table
and restart the server to change mobs.

**Attack pad (`ActionPad.cpp`, bottom right, Mobile Legends layout; inventory button above it, health bar bottom middle, joystick bottom left; walking by hand ends an attack):** tap the sword to attack the focused monster (the nearest when none is focused); swipe up or the person button focuses the next hero; swipe down or the skull button the next monster. Focusing a hero only marks it.

**Range and attack speed (`V12`):** tiles are discrete (an integer grid). Reach is a round area, `dx² + dy² <= r(r+1)`, so range 1 is the eight tiles around. `hero.attack_range`: rifle 7 (`V26`), mage and medic 4, warrior 1; monsters `mob.attack_range` 1. `attack_speed` 100 hits every 1.6 s, 200 every 0.8 s. A tap selects, the sword starts the attack. The attack look is `HeroFx.cpp` (aim pose, kick, shot line) until there are attack clips.

**Bloody Grenade (dummy skill, rifle only):** `UseSkill` skill 0. Thrown at the focused mob, else the nearest, within attack range; bursts after 0.6 s over radius 2 (the same round rule) for 5000 damage, ignoring armor. No cooldown or cost yet; only one in the air per hero. `SkillCast` shows it to everyone near.

## Gold

`mob.gold_max` (`V16`, first guess `level * 3`) caps a kill's drop: a random 0 to the cap for the killer. The server sends `GoldDrop` (tile, amount, pick delay) to that player only and adds the gold to `hero.gold` 1.9 s later (1.5 s on the floor, 0.4 s flying). The client draws it (`HeroFx::DropGold`): coins burst out, lie on the floor, fly to the hero, "+N gold". A lost message only loses the animation, not the gold.

## Experience, levels and attributes (`V17`)

A kill gives `mob.exp_reward` (first guess `level * 5`) to the killer. Level 1 needs 1000 exp, each next level 1.2 times the one before; exp is counted within the level. Each level gives 5 points (as in Diablo II: Resurrected and MU) for STR, AGI, ENE; a new hero has 70 in its class's attribute (rifle AGI, warrior STR, mage and medic ENE) and 50 in the others. Free points are derived from level and the sum of attributes. Effects (`HeroStore`), per point above the starting value: +1 damage for the class's own attribute; AGI also gives 1 armor per 10 and 0.5 attack speed per 5, for every hero. No attribute gives health or mana. The client opens the window with the button above the inventory (`StatsRequest`, `AddStat`, `Progress`).

## Tiers and spots (`V20`)

`mob.tier`: 0 mob (the lowest, all twelve today), 1 elite, 2 boss. The server sends one `MobSpot` per place on the hero's map after `Welcome` (position, level range, highest tier); the minimap and the big map draw a skull there: red mob, purple and gold elite, large black and red boss. Monsters are made and wander only on open ground (every tile within two steps walkable) and are made at least four tiles apart where the area allows.

## Ranged kinds and spot levels (`V21`)

Ranged (attack range 5): Stone Golem, Chimera, Cyclops, Labyrinth Guard, Dryad, one at each spot; their hits carry damage flag 32 and the client draws a purple bolt. Spot levels: 1+ Dryad Woodlands, 15+ Labyrinth, 25+ Cyclopean, 35+ both volcano grounds; the maps show `N+ LVL`. Health and damage were scaled by `(new level + 4) / (old + 4)`, ranged damage a further 0.8. Placeholders: the workbench has no monster data.

## Bosses (`V22`)

Tier 2. **Cetus** (id 13, level 50, 20000 health, 70-100 damage, range 2, one of it, back after 30 s; 1 h later) lives in the shallow lake. Model: `cetus()` in `build_beasts.py`, on the quadruped skeleton and its clips, drawn 2.6 times as big. Numbers are placeholders.

Cetus attacks from 6 tiles (`V23`): a ranged boss (tier 2) hits every hero within 2 tiles of its target; damage flag 64 makes the client draw the water jet and splash.

## Farming camps and the elite (2026-12-20, `V29`)

This replaces the spot levels, spawn counts, respawn times and rewards written above.

- Each of the twelve normal monsters has its **own camp of 11** (`V32`) (radius 3 tiles, wandering 2), **back after 2 seconds** (`V32`). Camps are at least 12 tiles apart, so a hero standing in one can farm it for hours.
- At most **3 normal monsters go for one hero** at the same time (one that is hit fights back anyway), and a kill **heals 8 %** of the hero's health.
- **Attacking goes on by itself:** when the focused monster dies, the client takes the nearest living one within 9 tiles. Walking by hand or tapping the ground stops it. This needs the game open; nothing farms for a hero that is logged out.
- Camp levels 1, 3, 6 (Woodlands), 10, 14, 18 (Labyrinth), 23, 28 (Cyclopean), 33, 38, 43, 46 (volcano). Experience per kill is a thirtieth of the level's need, so about 30 kills are a level on arrival at a camp. Health is about four hits.
- **One elite:** Elder Chimera (id 14, tier 1, level 40, 5000 health) at tile 236, 204, east of the volcano; back after 15 s. **One boss:** Cetus, back after 30 s. Everything else is tier 0.
- Land City only. All numbers are first guesses to be tuned in play; Cetus is still far too strong for a low hero.
