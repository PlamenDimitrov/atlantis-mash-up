# Hand-made LODs for gear pieces (instructions)

Written 2026-12-21. For whoever builds the models in Blender (`game/unreal_export/build_gear.py` and the per-hero scripts). Start with the Rifle, then Mage, Warrior and Medic.

**Proposed change, not in force:** making LOD0 and LOD1 by reducing an HD master, with LOD2 still by hand. See [end-to-end-hd-modeling](../../end-to-end-hd-modeling/README.md). Until its test is approved, the rules below apply.

## Why

Today LOD1 and LOD2 of every gear piece are made by Unreal's automatic reduction (`regenerate_lod` in `import_gear.py`), about 30 % and 15 % of the vertices of LOD0. It does not know which shapes matter, so small pieces break: the Rifle helm has 56 vertices at LOD0, 15 at LOD1 and 8 at LOD2, which is nothing. The hero's body already has hand-built LODs (11,906 / 5,352 / 744 triangles); the gear should too. LOD0 is the full detail, LOD2 the lightest.

## What to build

For each piece (head, helm, armor, gloves, pants, boots, weapon, and for the other heroes the shield), build **three meshes of the same piece** in the build script, one function with a `lod` argument:

| LOD | Triangles (of LOD0) | Keeps | Leaves out |
|---|---|---|---|
| 0 | 100 % | everything as today | |
| 1 | about 45 % | all large and medium shapes, the outline from every side, the glowing parts, trims thick enough to see at a normal zoom | stitches, rivets, buckle tongues, inner and underside faces, thin trims, small straps |
| 2 | about 20 %, but never below the floor | the big shapes only: the silhouette from the camera's side (above and slightly in front), the main colour areas, the glow | everything else |

**Floor for small pieces:** the helm at LOD2 keeps its dome, brim and crest (at least about 60 triangles), the gloves at least 40, so a piece never turns into a few triangles. The weapon keeps its barrel, stock, glow strip and the rings.

Rules for every LOD of a piece:
1. **Same skeleton, same bone names, same weights.** Weights are copied or re-made from the neighbouring bones; no unweighted vertex. The piece must follow the body exactly like LOD0 (it is drawn with the leader pose).
2. **Same position, scale and pivot** as LOD0, so the piece does not jump when the LOD switches. The outline from the front, the side and the top must overlap LOD0 closely; check by overlaying the three.
3. **Same material and palette.** One material per hero, the palette texture, nearest filtering. Colour comes from the UV position in the palette, so keep the UV islands on the same palette colours as LOD0; the glow is palette alpha 255.
4. **Shapes, not reductions.** Build LOD1 and LOD2 from simpler primitives (fewer segments on cylinders and spheres, boxes with bevels removed), not with a decimate modifier. Merge, do not stack: no pieces inside other pieces.
5. **Closed outside only.** Remove faces nobody can see (inside of armor, back of plates). No holes where the body shows through. The naked region (G0) under armor stays as it is.
6. **Limits:** per LOD and per piece, see "Model boundaries for every hero" in `README.md`. If the pieces together are above the LOD2 total, cut the pieces the camera sees least (back, boots) first.

## Export and import

1. Export one FBX per piece and LOD: `rifle_male_helm_g1.fbx` (LOD0, as now), `rifle_male_helm_g1_lod1.fbx`, `rifle_male_helm_g1_lod2.fbx`, in `game/characters/<hero>/gear/`. Same export settings as LOD0.
2. `import_gear.py` imports LOD0 as today, then for each piece **imports LOD1 and LOD2 from those files** (`SkeletalMeshEditorSubsystem.import_lod`) and no longer calls `regenerate_lod`. A piece without LOD files keeps the automatic reduction.
3. Set the LOD screen sizes about 0.5 (LOD1) and 0.25 (LOD2), as in `CLAUDE.md`. The quality tab can force a LOD (Model detail dropdown) for checking.

## Check before saying it is done

1. Render each piece and the whole hero at LOD0, LOD1 and LOD2 from the game camera (above and a little in front) at the size a hero has on screen (about 20 % of the screen height), side by side. LOD1 must be hard to tell from LOD0; LOD2 must show the same silhouette and colours.
2. In the editor, Quality tab, Model detail: LOD0, LOD1, LOD2 on the dressed hero while it walks. No pieces missing (the helm!), no holes, no pieces floating off the body.
3. Print the triangle counts per piece and LOD (the build script's output) and put them in the table in `README.md`.
4. Run the vertex count from the editor (`SkeletalMeshEditorSubsystem.get_num_verts`) for every piece at every LOD to prove the import took the hand-made ones.

## Documenting this kind of work

A change to how models are built goes in this folder in the same commit: what was built, the script, the triangle counts and what was left out. Rules for the models themselves are in `README.md` ("Pipeline" and "Budgets").
