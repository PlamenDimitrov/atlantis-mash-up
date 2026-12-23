# Painted hero models: rules for every agent

**First rule: as light as possible.** Drawing work on the phone is what costs, texture memory is cheap. If something can be painted, paint
it. Use the full texture size for sharp paint, and spend triangles only on the outline and on joints that bend.

All heroes are rebuilt the way the Mage was (`blender/mage/`, read-only: open `head/`, `g0/`, `g1/` and `staff-water/` as the example
and copy their build, painting and export code). The pictures in `game/inspiring images/<hero>/` decide the look.
Also read `CLAUDE.md` and `architecture/optimizations/graphics/README.md`. Where they differ from this file, this file wins.

Grade 0 is plain leather: browns, cloth and dull brass, no teal, no blue, no gems and no glow, also where the picture shows them. **Grade 1 is the Water set for every hero**: blue cloth or enamel, brass and gold metal, glass with water,
light blue glow. The weapon shows the theme most.

Each hero keeps its own character: the Mage soft and smooth, the Warrior broad with big chiselled planes, the Rifle hero sporty with
gadgets, the Medic neat and friendly. Same painting method, different shapes.

## Draw it, do not model it
- Few triangles, beautiful outline. Triangles go only where they change the silhouette or where a joint bends.
- Everything else is painted: folds, seams, laces, buckles, stitches, gold scrolls, thin trims, muscle and cloth shading.
- Paint clean and sharp, like the pictures: base colour, one soft shadow tone, one light tone, light from above.
  Sample the colours from the pictures. Do not paint the black outline around the figure and no green edges.
- You may project the pictures on the model as a guide or a base, then repaint what is blurred, stretched or hidden.
- Smooth shading everywhere; hard edges only on metal plates and gems.

## Skeleton, size, seams
Reference files, read-only, for skeleton, size and grip, not for looks:

| Hero | Reference | Top of the hair or head |
|---|---|---|
| Rifle (male) | `game/characters/rifle/gear/rifle_male_*.fbx` | 176.8 cm |
| Warrior (male) | `blender/warrior/grade0/armor-set-v6/*.fbx`, weapon in `game/characters/warrior/gear/` | 202.7 cm |
| Medic (female) | `game/characters/medic/gear/medic_female_*.fbx` | 168.4 cm |

- Same armature, bone names, scale, axes and origin. Every vertex weighted, at most 4 bones, weights add up to 1.
- The joints stay where the skeleton has them. Where a picture's limbs are longer, fit the drawing to the skeleton.
- Each piece includes the bare skin it covers. Players mix grade 0 and grade 1, so both share one body and the same seams, overlap by
  2 to 3 cm and have the same skin colour there. Pants reach down to the knee under the boots, armor covers neck, upper arms and waist.
- Skin colours are defined once a hero, in `blender/<hero>/head/skin.txt` (hex: base, shadow, light).
- A sheet seen from both sides (cape, skirt, loose plate) gets its own back faces: the game draws one-sided.
- Weapon: grip place, direction and thickness of the hero's present grade 1 weapon file, weighted to `hand_r` only. The right hand is a
  closed fist round it. The Rifle hero's left hand also holds the barrel: keep the length and place of `rifle_male_weapon_g1_hq.fbx`.

## Triangles: these are ceilings, not targets
Go lower wherever the outline still looks good from the game camera. The whole dressed hero stays under 10,500, far away under 600.

| Piece | LOD0 | LOD2 (by hand) |
|---|---|---|
| head (with hair, beard) | 3400 | 130 |
| helm | 400 | 50 |
| armor (with cape) | 2000 | 115 |
| pants | 1700 | 65 |
| gloves (both, with hands) | 950 | 45 |
| boots (both) | 1000 | 65 |
| weapon | 900 | 120 |
| drone (Medic, no skeleton) | 700 | 84 |

LOD1 is made at import, with 75 % of the triangles. LOD2 uses the same texture and the same UV places.

## Textures
- One material and one texture per project, PNG: 1024 x 1024 at most, weapons and drone 512 x 512. No images inside the FBX.
- It is drawn with smooth filtering and mipmaps: keep 8 px of painted colour around every UV island.
- Mirrored parts may share UVs, but nothing may look mirrored on the face or the front of the chest.
- Glass and water are painted, never transparent: reflections, bubbles and a water line drawn on a solid surface.
- Glow: a second PNG `<texture>_glow.png`, same size, black with only the glowing parts white.

## Drone (Medic)
Static mesh without armature, same origin, size and front as `game/props/drone/medic_drone_hq.fbx`. Files `medic_drone_hq.fbx`,
`medic_drone_hq_lod2.fbx`.

## Files, in `blender/<hero>/<project>/`
Projects: `head`, `g0`, `g1`, `weapon-water`, for the Medic also `drone`. In each: `<project>.blend`, `build.py` (makes everything again),
`<hero>_<project>.png` and its glow, and per piece `<hero>_<male or female>_<piece>_hq.fbx` and `..._hq_lod2.fbx` (mesh and armature only).
Pieces: head, helm_g1, armor_g0, armor_g1, pants_g0 and so on, weapon_g1.

## Work fast: first version, then the user looks
- Build it once, export, make ONE picture sheet `sheet.png` (front, side, back, 3/4 in one image), look at it once.
  Fix only what is plainly broken (holes, missing or wrongly coloured parts), then stop and report. At most two renders.
- One short check in `build.py` itself, printed at export: triangles per piece, every vertex weighted, height.
- No other checks: no re-import of the FBX, no pose tests, no mixed-gear tests, no part by part comparison, no extra
  test scripts. The user judges the look and asks for corrections; the importer checks the rest.
- LOD2 can be rough. Do not polish it.

Write only in your own folder. No Unreal import, no edits to existing files, no commit.
Report in a few lines: triangle counts, the path of sheet.png, and anything you know is wrong.
