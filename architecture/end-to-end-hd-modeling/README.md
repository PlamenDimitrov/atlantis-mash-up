# End-to-end HD modeling

**Status: proposal (2026-12-22). Nothing here is built or tested.** `[ ]` means not done. Do phase 1 first. The later phases start only if the user approves its result.

Until then the current rules stay in force: the build scripts in `game/unreal_export/` are the source of every model, and [hand-made-lods.md](../optimizations/graphics/hand-made-lods.md) applies.

## The idea

Keep one high-detail **master** Blender project per hero. Make small changes there, and let a script produce the lighter game models from it.

**Problems it solves:**

- A small tweak today means regenerating a model, from an image or through a build script.
- A model generated within a triangle limit has no fuller version to go back to.
- The gear parts are made separately, so it is hard to judge or adjust the whole set together.

## The workflow

| Step | What happens | By |
|---|---|---|
| 1. Collect | Import skeleton, body, head, weapon and the 5 gear parts (helm, armor, gloves, pants, boots) into one master `.blend` | Script |
| 2. Detail | Model or sculpt the HD detail, and make later tweaks | Hand or script |
| 3. Reduce | Copy each part and cut the copy to its triangle target | Script |
| 4. Bake | Put the lost detail into a texture (optional, see "Textures") | Script |
| 5. Weights | Copy bone weights from the master to the reduced part | Script |
| 6. Export | One FBX per part and LOD, then `import_gear.py` | Script |
| 7. Check | Compare with the current model at game camera distance | User |

After a tweak in step 2, steps 3 to 6 are run again. They must need no hand work, except for LOD2.

## Rules

1. **The master is never reduced.** Scripts work on copies and do not save over the master.
2. **Parts stay separate objects.** Players swap gear piece by piece, so never join the set into one mesh.
3. **Subdividing is not detail.** It adds triangles, not information. HD detail has to be modelled or sculpted.
4. **The outline does not move.** From the game camera, every LOD stays within about 3 cm of LOD0.
5. **Everything else in "Model boundaries for every hero"** ([graphics/README.md](../optimizations/graphics/README.md)) still applies: same skeleton, bone names, position, scale and pivot, and no unweighted vertices.
6. **One source per hero.** Once a hero is converted, its master is the source and the old build script is no longer run for it. Otherwise the script would overwrite hand-made changes.

## Triangle targets

The limits belong to [graphics/README.md](../optimizations/graphics/README.md); if the two differ, that file is right. They are for the whole dressed hero: head, 5 gear parts and weapon.

| LOD | Limit | Method |
|---|---|---|
| Master | No game limit, only what Blender handles comfortably | Modelled or sculpted |
| HQ (High preset) | 35,000, no part above about 8,000 | Automatic |
| LOD0 | 20,000 | Automatic, then a visual check |
| LOD1 | About 45 % of LOD0, so 9,000 at most | Automatic, probably with some fixes |
| LOD2 | About 700 | **By hand** |

**Why LOD2 stays by hand:** automatic reduction does not know which shapes matter. Unreal's reduction left the Rifle helm with 8 vertices.

**Reducing well:**

- Give each part its own target, not one percentage for the whole hero.
- Protect the outline, the joints (elbows, knees, shoulders) and the colour borders.
- Remove faces nobody can see before reducing.

## Textures

Reducing triangles throws detail away. Baking is what keeps it, as colour, shading or a normal map.

Our heroes use one small **palette texture**, where the UV position picks a flat colour. That causes two problems:

- **Colour smearing:** a reduced triangle can cross a colour border. The borders must be protected.
- **No room to bake:** baking needs a proper UV unwrap and a real texture (1024 px at most, 512 px for small parts).

| Option | Look | Cost |
|---|---|---|
| **A. Keep the palette** | Shapes only, flat colours | Nothing new |
| **B. Bake colour and shading** into one texture per hero | Folds, rivets and soft shadows stay visible | New unwrap, more texture memory. Swappable gear needs a shared layout or a texture per part |
| **C. B plus a normal map** | Detail also reacts to light | A second texture and a heavier material |

**Start with A.** Try B only if the reduced armor looks too plain. A hero fills about 20 % of the screen height, so small detail shows mostly in the inventory and in close-ups.

## Files (proposed)

| What | Where |
|---|---|
| Master | `game/characters/<hero>/<hero>_<male or female>_master.blend` (Git LFS) |
| Reduce and export script | `game/unreal_export/build_from_master.py` |
| Output | `game/characters/<hero>/gear/`: `<piece>.fbx`, `<piece>_lod1.fbx`, `<piece>_lod2.fbx`, `<piece>_hq.fbx` |

`import_gear.py` already reads these output names. A master is binary and cannot be merged, so only one person or agent edits it at a time.

## Tasks

### Phase 1: test with the Rifle armor

The Rifle's HQ set is about 59,000 triangles, so it can serve as a first master, and it has to be cut to 35,000 anyway.

- [ ] Create `rifle_male_master.blend` with the skeleton, body and HQ parts as separate objects. Change no existing file.
- [ ] Write `build_from_master.py` for one part: copy, reduce, weights, export. Write the test output to a separate folder, not over the current gear.
- [ ] Make LOD0 and LOD1 of the **armor** at the triangle counts of the current armor, so the comparison is fair.
- [ ] Render old and new side by side from the game camera, standing and in a running pose.
- [ ] Make one small tweak in the master and run the script again. Note how long it takes and what needed hand work.
- [ ] Write the results in this file. **The user decides whether to continue.**

**It passes when** the new armor looks at least as good as the current one at the same triangle count, has no holes or smeared colours, bends cleanly at the joints, and a tweak needs no repair by hand.

### Phase 2: the whole Rifle

- [ ] Reduce the other parts. Cut the HQ set to 35,000, including its 30,000-triangle head.
- [ ] Import into Unreal and check all LODs while walking (Quality tab, Model detail).
- [ ] Decide on texture option A, B or C, and measure texture memory on the test phone.
- [ ] Update `hand-made-lods.md` (rule 4 forbids the Decimate modifier), `graphics/README.md` and `CLAUDE.md` for converted heroes.

### Phase 3: the other heroes

- [ ] Mage, Warrior and Medic, one at a time, each checked in the editor before the next.

## Open questions (for the user)

- Will you edit the master by hand in Blender, or should agents make the tweaks through scripts?
- Which texture option, after seeing the phase 1 armor?
