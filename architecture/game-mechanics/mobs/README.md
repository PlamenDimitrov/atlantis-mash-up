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

All names come from public-domain mythology. 10 are two-legged (Manny's skeleton, `SK_Mannequin`); the Chimera, the Nemean Hound,
the Elder Chimera (elite) and Cetus (boss) are four-legged (`SK_Quadruped`, one shared rig).

## Painted models, sizes and hits (2026-12-22, the current look)

- **Models:** `blender/mobs/<name>/` (build script, painted texture, glow picture, full and far model), 1,500 to 2,600 triangles, LOD2 at most 250.
  `import_painted_mobs.py` (editor open, Play stopped) imports them over the old ones; LOD1 is reduced to 75 % by Unreal. Do not run
  the old `import_mobs.py` again: it would bring the old models back.
- **Sizes:** `Breeds` in `Mobs.cpp`. Camp monsters are 1.0 to 2.0 m tall, so a camp does not hide the fight; the Elder Chimera 2.4 m and
  Cetus 4.4 m stay big. The tap area does not shrink with the model.
- **Hits:** `ShotFx::Strike`, one style a kind, also in `Breeds`. The clip strikes 0.41 s after the server's message (`StrikeAfter`); the effect and the
  damage number wait for that moment, and for the flight of a thrown one. Looks only. Low and Flat draw about half the pieces.
  From near: Faun dagger, Bull Fighter sword, Minotaur axe, Elder Chimera claws, Nemean Hound fire bite, Rock Troll and Mountain Ogre
  ground pound, Treant roots. Thrown: Dryad leaves, Labyrinth Guard spear, Stone Golem boulder, Cyclops lava boulder, Chimera fire breath.
  Cetus: the water jet with a splash.
- `Atlantis.Strike` (console, editor level, not in Play) shows one hit standing still, for pictures.

## Pipeline of the first, plain models and of the clips (scripts in `game/unreal_export/`, output in `game/characters/mobs/`)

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
`2000 / (1 + speed / 100)` ms (45 gives about 1380 ms). Attack range in tiles by class: rifle 7, mage 4, medic 4 (6 with her beam), warrior 2 (`V37`, was 1).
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
names are drawn by `CombatOverlay.cpp`: a health bar on each monster (elites and bosses also a tiny name), a green ring under the cursor (thicker on the focused one), the hero's health bar and damage numbers.

**Admin page:** Mobs (thumbnail, name, level, spawn, health, armor, damage, alive count) and Map (walk-map ground, heroes,
bots, monsters live; pick an online hero and click to teleport it). The server reads the `mob` table once at start, so edit the table
and restart the server to change mobs.

**Attack pad (`ActionPad.cpp`, bottom right, after `game/inspiring images/game menu controls design.webp`: a large sword, three skill places in an arc, the learned passives in a row, the bag, skills and stats buttons above; face, health, mana, experience, damage, armor, gold and settings top left in `PlayerHud.cpp`; joystick bottom left in `BP_AimHUD`; pictures from `build_hud_art.py` and `import_hud.py`; `Atlantis.BagShot hud <class> <file>` saves a picture of it; walking by hand ends an attack):** tap the sword to attack the focused monster (the nearest when none is focused); swipe up or the person button focuses the next hero; swipe down or the skull button the next monster. Focusing a hero only marks it.
Since 2026-12-22 the HERO button sits up right of the sword and the MOB button down left; the sword slides between them, across its blade: up
or up right takes the next hero, down or down left the next monster, and a tap on a button does the same. The hero panel has no portrait, only the bars.

**Range and attack speed (`V12`):** tiles are discrete (an integer grid). Reach is a round area, `dx² + dy² <= r(r+1)`, so range 1 is the eight tiles around. `hero.attack_range`: rifle 7 (`V26`), mage and medic 4, warrior 1; monsters `mob.attack_range` 1. `attack_speed` 100 hits every 1.6 s, 200 every 0.8 s. A tap selects, the sword starts the attack. The attack look is `HeroFx.cpp` (aim pose, kick, shot line) until there are attack clips.

**Bloody Grenade (dummy skill, rifle only):** `UseSkill` skill 0. Thrown at the focused mob, else the nearest, within attack range; bursts after 0.6 s over radius 2 (the same round rule) for 5000 damage, ignoring armor. No cooldown or cost yet; only one in the air per hero. `SkillCast` shows it to everyone near.

## Gold

`mob.gold_max` (`V16`, first guess `level * 3`) caps a kill's drop: a random 0 to the cap for the killer. The server sends `GoldDrop` (tile, amount, pick delay) to that player only and adds the gold to `hero.gold` 1.9 s later (1.5 s on the floor, 0.4 s flying). The client draws it (`HeroFx::DropGold`): coins burst out, lie on the floor and fly to the hero; then "+N gold" shows beside the bag button (`Gains.h`, which also shows the experience gained above the exp bar). A lost message only loses the animation, not the gold.

## Experience, levels and attributes (`V17`)

A kill gives `mob.exp_reward` (first guess `level * 5`) to the killer. Level 1 needs 1000 exp, each next level 1.2 times the one before; exp is counted within the level. Each level gives 5 points (as in Diablo II: Resurrected and MU) for STR, AGI, ENE; a new hero has 70 in its class's attribute (rifle AGI, warrior STR, mage and medic ENE) and 50 in the others. Free points are derived from level and the sum of attributes. Effects (`HeroStore`), per point above the starting value: +1 damage for the class's own attribute; AGI also gives 1 armor per 10 and 0.5 attack speed per 5, for every hero. No attribute gives health or mana. The client opens the window with the button above the inventory (`StatsRequest`, `AddStat`, `Progress`).

## Tiers and spots (`V20`)

`mob.tier`: 0 mob (the lowest, all twelve today), 1 elite, 2 boss. The server sends one `MobSpot` per place on the hero's map after `Welcome` (position, level range, highest tier); the minimap and the big map draw the user's marks there: mob an aqua target, elite crossed swords, boss a crown (1.45 times as large). Pictures in `game/ui/map-marks/`, imported by `import_map_marks.py`; the admin map has copies in `admin-ui/public/map/`. Monsters are made and wander only on open ground (every tile within two steps walkable) and are made at least four tiles apart where the area allows.

## Ranged kinds and spot levels (`V21`)

Ranged (attack range 5): Stone Golem, Chimera, Cyclops, Labyrinth Guard, Dryad, one at each spot; their hits carry damage flag 32 and the client draws what that kind throws (see above). Spot levels: 1+ Dryad Woodlands, 15+ Labyrinth, 25+ Cyclopean, 35+ both volcano grounds; the maps show `N+ LVL`. Health and damage were scaled by `(new level + 4) / (old + 4)`, ranged damage a further 0.8. Placeholders: the workbench has no monster data.

## Bosses (`V22`)

Tier 2. **Cetus** (id 13, level 50, 20000 health, 70-100 damage, range 2, one of it, back after 30 s; 1 h later) lives in the shallow lake. Model: `cetus()` in `build_beasts.py`, on the quadruped skeleton and its clips, drawn 2.6 times as big. Numbers are placeholders.

Cetus attacks from 6 tiles (`V23`): a ranged boss (tier 2) hits every hero within 2 tiles of its target; damage flag 64 makes the client draw the water jet and splash.

## Farming camps and the elite (2026-12-20, `V29`)

This replaces the spot levels, spawn counts, respawn times and rewards written above.

- Each of the twelve normal monsters has its **own camp of 11** (`V32`) (radius 3 tiles, wandering 2), **back after 2 seconds** (`V32`). Camps are at least 12 tiles apart, so a hero standing in one can farm it for hours.
- At most **3 normal monsters go for one hero** at the same time (one that is hit fights back anyway), and a kill **heals 8 %** of the hero's health.
- **Attacking goes on by itself only in AUTO** (the button beside the bag, see `../skills/README.md`): when the focused monster dies, the client takes the nearest living one near the farm spot, and changes to a clearly closer one (1.5 tiles) while still walking there; a monster the player tapped is kept. In MANUAL the hero stops after the monster he was sent at. This needs the game open; nothing farms for a hero that is logged out.
- Camp levels 1, 3, 6 (Woodlands), 10, 14, 18 (Labyrinth), 23, 28 (Cyclopean), 33, 38, 43, 46 (volcano). Experience per kill is a thirtieth of the level's need, so about 30 kills are a level on arrival at a camp. Health is about four hits.
- **One elite:** Elder Chimera (id 14, tier 1, level 40, 5000 health, reaches 2 tiles since `V41`) at tile 236, 204, east of the volcano; back after 15 s. **One boss:** Cetus, back after 30 s. Everything else is tier 0.
- Water City (`V42`) copies these numbers, see below. All numbers are first guesses to be tuned in play; Cetus is still far too strong for a low hero.

## Water City monsters (`V42`)

Ids 16 to 29, each with the level, strength and rewards of the Land City monster of the same step, so both starting cities are equally hard. The levels 50 to 115 on the drawings are not used.

- Camps: Reef Piranha 1, Spikeback Puffer 3 (Shallow Reefs); Razor Barracuda 6, Lancer Swordfish 10 (Triton Corridors); Venom Lionfish 14, Thornback Ray 18, Trench Moray 23, Ironshell Crab 28 (Hippokampos Grove); Hammerhead 33, Storm Eel 38 (Eastern Rise); Abyss Angler 43, Magma Gulper 46 (Gorgon Depths). Elite: Old Ironjaw 40. Boss: Kraken 50.
- Models in `blender/mobs/`, clips by `build_water_mob_clips.py`, import by `import_water_mobs.py`. Each has its own skeleton and its own four clips (`bOwnClips` in `Mobs.cpp`).

## Under-Labyrinth (map 3, `V44`, places `V49`)

The user's rule (23 Dec 2026): the whole square, places at least 41 tiles apart, every kind in one place only, except the last mob (Maze Spectre, 3) and the last elite (Oracle of Hades, 2).

- **8 spots** of 6 or 7 mobs (back after 2 s), **9 elites** (back after 30 s), **4 bosses** (back after 5 min). Ids 30 to 35 mobs, 36 to 43 elites, 44 to 47 bosses. Levels 105 to 200 as on the drawings; health, damage and rewards are first guesses, not balanced.
- Change the layout in `game/unreal_export/blueprint_under_labyrinth.py` (`game/maps/dungeon/blueprint.png`); `build_under_labyrinth.py` makes the walk map and `places.json` from it and prints the rows for a new `mob_spot` migration. The portals and the spawn tile are in `World.PORTALS` and `WalkMaps.java`.
- Two tunnels (walk map bit 32, Caverns - Maze and Gorgon - Forges): shortcuts where a hero only walks, at half speed. They make the way from the camp to Talos 40 % shorter.
- The level `L_Dungeon` is made from that walk map: `build_dungeon_level.py`, `export_dungeon_level.py` (Blender), then in the editor `import_dungeon_level.py` and `build_level_dungeon.py`. Lamp light is painted into the corners' colours, so the level has one weak sun and no lamps. The pieces have no collision; a hidden slab carries the hero.
- **One kind can stand in several places:** table `mob_spot`. A kind without rows there uses the one place in its own `mob` row.
- Models are in `/Game/Characters/Mobs/`. The two scarabs, Cerberon and the Gear Gorgon have their own skeleton and clips (`import_water_mobs.py`), the Gear Hound is on `SK_Quadruped`, the others on Manny (`import_painted_mobs.py`).

## Meridian (map 8, `V50`, 2026-12-23)

The city of clocks, levels 600 to 700. Built the same way as the Under-Labyrinth.

- The city is a clock face: twelve squares on the outer street, walked clockwise from the station, a round canal, six squares on the inner street, the Clockmaker in the middle. Two slow steam tunnels cut the way to him from about 1030 to 460 tiles.
- **8 groups of mobs** (five of 7; the last mob, the Brass Constable, three of 10 for parties), **9 elites** (the Tower Guard twice, the Twin Duellists stand as two), **4 bosses**. Ids 48 to 53 mobs, 54 to 61 elites, 62 to 65 bosses. A kind has one level, so all three Constable groups are 685. Health, damage and rewards go on along the Under-Labyrinth's line: first guesses, not balanced.
- Change the layout in `blueprint_meridian.py`, then `build_meridian.py` (walk map, places, `allocation.png`, rows for a new migration), `build_meridian_level.py`, `export_dungeon_level.py -- --map meridian`, and in the editor `import_dungeon_level.py` and `build_level_dungeon.py` with `MAP = "meridian"`. Big map: `paint_maps.py meridian`, `import_maps.py`.
- The Clock Spider and the Midnight Bell have their own skeleton and clips; the others are on Manny.

## Port Mercy, Cinder Forum, Ravnsfjord, Hinokawa (maps 4 to 7, `V52`, 2026-12-23)

| Map | Levels | Ids | Mobs, elites, bosses | Start |
|---|---|---|---|---|
| 4 Port Mercy | 500 to 600 | 66 to 83 | 6, 8, 4 | (20, 17) |
| 5 Cinder Forum | 200 to 300 | 84 to 101 | 6, 8, 4 | (24, 24) |
| 6 Ravnsfjord | 300 to 400 | 102 to 119 | 6, 8, 4 | (220, 31) |
| 7 Hinokawa | 400 to 500 | 120 to 137 | 6, 8, 4 | (32, 26) |

- Each map has 21 places at least 41 tiles apart: the last mob stands three times (groups of 10, for parties), the last elite twice. Health and damage lie on the line from the Under-Labyrinth to Meridian; first guesses, not balanced.
- The kinds, places and spells are in `game/maps/<map>/mobs.json`; the layout in `blueprint_<map>.py` or `plan_<map>.py`. Rebuild like Meridian, with `MAP = "cinderforum"`, `"ravnsfjord"` or `"hinokawa"`.
- Port Mercy keeps the walk map of `watercity2`; its land is `build_port_mercy_level.py` (`MAP = "watercity2"`), then its harbour: `build_props_port_mercy.py`, `import_port_mercy.py`, `dress_port_mercy.py`. Do not run the old `import_client_world.py`: it puts the bare sand back.
- Own skeleton and clips: Old Barnacle, Salamander Queen, Frost Serpent, Lantern Ghost, Spider Bride, River Dragon. The six gunmen are on Manny with their own gun clips (`clips_gunners.py`). A gun shot effect is missing; they use other hit effects.

## Spells and debuffs (`V51`, 2026-12-23)

- Table `mob_spell`: two for an elite, three for a boss (the third only below half health), none for a normal mob (taken away in `V53`, 2026-12-24). **The numbers are first guesses, not balanced.**
- `World.java`: the monster stops, the ground it will hit is marked (`MobCast`), and after the warning it hits every hero who still stands there. It never misses; stepping out is the defence. Normal mobs of one spot cast at least 2.5 s apart. The world reads the table at start: restart the server after a change.
- Effects on a hero (`Debuff`, one of each kind): poison, burn, bleed (damage each second), stun, root, slow, sunder (less armor). After a stun or root, 5 s without another. A safe zone, death or a new map clears them. Minions are not hit by spells yet.
- The game: `MobSpells.cpp` (state), marks in `CombatOverlay.cpp`, signs above the passives in `ActionPad.cpp`, the book in `BossBook.cpp` (`GET /game/api/monsters`). Pictures: `build_boss_book_art.py`, then `import_boss_book.py`.

## Spots and levels (the user's rule, 2026-12-23; not built)

- A **bonus or penalty on damage by level gap**: a hero far below a monster's level cannot farm it in comfort, even with buffs, so everyone uses the spots of their own level.
- The **last spots of a map are extra big**, because people of many levels gather there to reach the next map: on a map for 100 to 200, strong heroes farm the last spot from about 150, weaker ones from about 180.
