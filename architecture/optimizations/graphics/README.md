# Graphics quality and development guide

**Status: first pass of the debug button built** (`QualityPreset.cpp`, under the Debug menu button, not in Shipping). It starts in the preset chosen last time (Flat the first time, kept in the user's `GameUserSettings.ini`) and sets the own hero's LOD, shadows (off in Flat and Low), resolution, material quality level, bloom and Niagara quality. **Not wired:** "own hero only" shadows in Medium, the dark circle in Low, plain-colour materials, turning the hand-drawn shots and explosions down, crowd LODs, device profiles. What each preset sets is in `unreal/AtlantisMashUp/Config/QualityPresets.ini`, read on every preset change. Gear pieces get LOD1 and LOD2 from `import_gear.py`. **Crowd rule:** from `CrowdFrom` other heroes shown, they use `CrowdLod`; `CrowdFrom` is 100 for now, a placeholder for the real implementation, so it does not switch in practice.

**Making a new HD model:** follow [hd-workflow.md](hd-workflow.md).

## The idea

The camera is MU-style: fixed angle, little zoom. Heroes are nearly always the same size on screen, so choosing a model by distance saves little. **The quality preset chooses the model instead.** The player (or the phone model) picks the preset.

An LOD is only a lighter copy of the same hero. A preset is a whole list of settings, and the LOD is one of them. On phones, shadows, resolution and effects often cost more than hero triangles.

## Rules

1. **Four presets: Flat, Low, Medium, High.** No other quality switches in the game.
2. **Flat is for development.** It starts and runs fast, and new features are built and tested in it first. It is not offered to players.
3. **The preset never changes gameplay.** Same movement, same hit areas, same visible range and the same information on screen. A weak phone must not be a disadvantage, and High must not be an advantage.
4. **The preset is client-only.** It is never sent to the server.
5. **The player's own hero keeps the preset's model at every zoom level.** It never drops to a lighter one.
6. **Crowds may go lighter.** When many heroes are on screen, other players drop to a lighter LOD on any preset. The own hero does not.
7. **Same three models for all presets.** No separate models per preset.
8. **Numbers are decided on a slow test phone,** not on the PC.

## Presets (starting values, to be tuned)

| | Flat (development) | Low (weak phones) | Medium | High |
|---|---|---|---|---|
| Own hero model | LOD2 | LOD1 | LOD0 | LOD0 |
| Shadows | Off | Off, or a dark circle under the hero | Own hero only | Everyone |
| Resolution | Low | about 70% | about 85% | 100% |
| Effects (spells, glow) | Off | Minimal | Normal | All |
| Materials | Plain colours | Simple | Normal | Better lighting and shaders |

Medium and High share LOD0 on purpose. A hero fills about 20% of the screen height at normal zoom, so more triangles would not be seen. High looks better through shadows, lighting and effects.

With effects off or minimal, anything the player must react to (a danger area, a hit) still needs a simple visible sign. See rule 3.

## Development guide

**New features**

1. Build and test the feature in **Flat**. It must work fully there: if it needs shadows or effects to be understood, the design is wrong.
2. Add the look afterwards, for Medium first. Then decide what Low leaves out and what High adds.
3. Do one quick check in Low and in High before calling it done. Measure on the test phone when it adds effects, lights or many objects.

**New heroes**

1. Write a build script in `game/unreal_export/`. It makes all three LODs in one run, within the limits below.
2. One material and one palette texture per hero, at every LOD.
3. Build LOD2 from the big shapes only (leave out studs, trims, straps). See `build_warrior_male.py` and `hand-made-lods.md`.
4. Things that belong to the hero (a drone, a cape) are part of the hero's mesh with their own bone, not a separate object to draw.

**New effects (spells, glow, drone beam)**

1. Every effect has a Low version, or is switched off in Low.
2. Anything the player must react to has a simple sign that also shows in Flat.

## Hero models

Three LODs per hero, made by the build scripts in `game/unreal_export/`. Triangles:

| Hero | LOD0 | LOD1 | LOD2 |
|---|---|---|---|
| Rifle | 11,906 | 5,352 | 744 |
| Mage | 12,378 | 5,570 | 692 |
| Warrior | 17,664 | 7,932 | 690 |
| Medic and drone | 17,042 | 7,610 | 686 |

- The limits for every hero are in "Model boundaries for every hero" at the end of this file; the table above is what the bodies measure today.
- Why crowds matter: 40 heroes at LOD0 are about 600,000 triangles. At LOD2 they are about 28,000.

## How it will work in Unreal

- **Scalability** is Unreal's built-in system for this: each quality level is a list of settings, applied while the game runs.
- **Device profiles** choose the starting preset from the phone model. The player can change it in the settings, and that choice is saved.
- **Hero LOD:** the preset sets which LOD is used. The default choice by size on screen must not override it for the own hero.
- **Debug button:** next to AIM and HERO, cycles Flat, Low, Medium, High so they can be compared live. Debug builds only.
- Applying a preset is event-driven: once at start and once per change, never per frame (see [EVENT_DRIVEN.md](../../../unreal-mcp/EVENT_DRIVEN.md)).

## Open points

- **LOD switch distances are still the import values.** Until the presets exist, Unreal picks the LOD by size on screen.
- **The crowd number is not decided:** how many heroes on screen before others go lighter.
- **The project uses mobile deferred shading** (`r.Mobile.ShadingPath=1`) for every device. Whether forward shading suits weak phones better needs a test on a phone.
- **Not tested with 40 heroes, and not measured on a phone.**

## Hero gear (items)

- A hero is the head mesh plus one skeletal mesh per region (helm, armor, gloves, pants, boots, right weapon), all on Manny's skeleton and following the body through a leader pose. Basic leather (grade 0, worn by default) and grade 1 items exist per hero: `/Game/Items/<Hero>/SKM_<Hero>_<Slot>_G<grade>`.
- Built by `game/unreal_export/build_gear.py`, imported by `import_gear.py`, applied by `HeroGear.cpp`.
- **Open cost:** a dressed hero is about 7 skeletal mesh components. Before a crowd of 40 heroes, merge the pieces into one mesh at runtime (or LOD them to fewer pieces) and measure on the test phone. Every piece has 3 LODs (see "Model boundaries" below).

## Model detail dropdown (2026-12-20)

The Quality tab has a "Model detail" dropdown (LOD0, LOD1, LOD2) under the preset button. It shows the model detail of the current preset (`HeroLod` in `Config/QualityPresets.ini`) and can be forced by hand, for example Flat with LOD2 changed to LOD0 to see the real hero on a phone. A forced pick applies to the own hero and the other heroes and holds until the next preset is chosen, which puts that preset's own detail back. All Rifle, Mage, Warrior and Medic pieces (head, armor, gloves, pants, boots, helm, weapon) have 3 LODs, checked in the editor on 2026-12-20. Monsters are not affected.

## Model boundaries for every hero (2026-12-21)

The same limits apply to Rifle, Mage, Warrior, Medic and any hero added later. Triangles are counted in Blender (build script output); the editor's `get_num_verts` counts vertices, which are about 40 to 60 % of the triangles on these models.

**Shipping set (what phones and crowds use).** Limits are for the whole dressed hero, head plus helm, armor, gloves, pants, boots and weapon at the same LOD:

| LOD | Dressed hero | Used by |
|---|---|---|
| LOD0 | 20,000 triangles at most | own hero on Medium and High |
| LOD1 | about 45 % of LOD0 | Low, and nearer heroes in a crowd |
| LOD2 | about 700 at most | Flat, and heroes in a crowd |

**LOD2 per piece** (a total of about 700, taken from the Rifle): head 160, helm 80, armor 190, gloves 60, pants 70, boots 70, weapon 150 (a second hand item shares what is left). A piece never goes under its floor: helm 60 (dome, brim and crest), gloves 40. LOD1 and LOD2 are built by hand in the build script (`hand-made-lods.md`), not reduced by Unreal, unless a test says otherwise.

**HQ test tier (the High preset, and Medium since 2026-12-22).** A high-detail look to judge the final result, not a shipping set:
- Lives in `/Game/Items/<Hero>HQ/`, same asset names as the normal set (`SKM_<Hero>_<Slot>_G<grade>`), built with `--hq`, files `<piece>_hq.fbx`. The normal set is never overwritten. High and Medium load it (`GearSet=HQ` in `Config/QualityPresets.ini`); a piece with no HQ version falls back to the normal one.
- Whole dressed hero at LOD0: 35,000 triangles at most, and no single piece above about 8,000. The Rifle HQ is at about 59,000 with a 30,000 triangle head: that is over this limit and is to be cut.
- LOD0 is detail inside the same outline as the normal LOD0, so nothing pops when the LOD changes. LOD1 may be made by Unreal at about 50 %; LOD2 stays hand-made, inside the shipping LOD2 budget above.
- The Mage (`import_painted_heroes.py`, `/Game/Items/MageHQ/`) is painted instead of modelled: one texture and one one-sided material per project, about 10,500 triangles fully dressed. Her models are 171.3 cm; `HeroGear` scales her to 164.
- The other heroes' heads and leather sets are painted the same way since 2026-12-22 (`blender/RULES.md`, same import script): Rifle 6,884 triangles without a weapon, Warrior 6,046, Medic 8,600 with her headphones (`SKM_Medic_Helm_G0`), far away 386, 394 and 444. The Medic's aquarium drone has 694 (far 76). The water sword has 638 (far 110) and the water relic 869 (far 115). Water drips off the sword and flies off in a cut (`HeroGear::SwordWater`): balls of the shared `ShotFx` sets, at most half of their 400, none on Flat and Low. The Water sets (22 December 2026, `blender/<hero>/g1`), without weapon: Rifle 6,314 with head and helmet in one model (far 370), Warrior 4,595 plus head (far 326), Medic 5,166 plus head (far 320); aquarium shields 306 and 330 (far 30), revolver 298 (far 54). Bag pictures of all items come from `render_item_images_hq.py`, then `upload_item_images.py`. Their grade 1 sets are still the old models.
- Cost: the first switch to a set compiles all its pieces on the game thread and can freeze the editor for minutes when memory is low (a 4 GB estimate per piece while 4 GB was free). Load the set once after start, close the emulators, and do not switch presets right after launch.

**Every model, every LOD:** same skeleton, bone names and weights as the base; same position, scale and pivot; one palette material per hero; no unweighted vertices; the outline from the game camera within about 3 cm of LOD0. Checks before saying done: triangle counts against these tables, vertex counts per LOD in the editor, and renders at LOD0, LOD1 and LOD2.

## Weapon shots

`ShotFx.cpp` draws shots that are 3D things (so far the Rifle hero's water bubble and splash): two sets of instanced spheres with one translucent material (`/Game/Effects/M_WaterShot`), at most 250 spheres at once. In Flat and Low (material quality 0) the bubble and splash stay and the tail, ground ring and rising bubbles are left out. Not measured on a phone yet, and not with many shooters at once.

The Mage's water staff (High and Medium presets) lets a small bubble rise about every 0.2 s (`UHeroGear::StaffBubbles`, a timer; `ShotFx::Bubble`), about five at a time for each hero seen.
