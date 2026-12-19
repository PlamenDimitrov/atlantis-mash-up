# Mobs (monsters) of Land City

Built 2026-12-19. **Built:** 12 models, skeletons, animations, imported into Unreal, a parade level. **Not built:** placing mobs in
levels, server spawns, AI, combat, stats (see `server-authoritative/MONSTERS_SPAWM_README.md` for the plan).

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
