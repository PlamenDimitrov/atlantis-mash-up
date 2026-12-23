# Mage models: rules for every part

The pictures in `game/inspiring images/` decide the look:
- `mage/mage face.jpeg`: face, hair, tiara
- `mage/mage set g0 leather.jpeg`: grade 0 clothes. `mage/mage set g1.jpeg`: grade 1 clothes.
- `warrior/image_e7b1cf01.jpg`: the Mage's two weapons, grade 0 wood (left) and grade 1 crystal (right). Make them as LONG
  STAFFS: head, wraps, rings and foot as in this picture, the shaft between them made long. They replace the staffs drawn
  in the set pictures, which only show the length.

Also read `CLAUDE.md` and `architecture/optimizations/graphics/README.md`. Where they differ from this file, this file wins.

## Draw it, do not model it
- Few triangles, beautiful outline. Triangles go only where they change the silhouette or where a joint bends.
- Everything else is painted: folds, seams, laces, buckles, stitches, gold scrolls, thin trims, muscle and cloth shading.
- Paint clean and sharp, like the pictures: base colour, one soft shadow tone, one light tone, light from above.
  Sample the colours from the pictures. Do not paint the black outline around the figure and no green edges.
- You may project the pictures on the model as a guide or a base, then repaint what is blurred, stretched or hidden.
- Smooth shading everywhere; hard edges only on metal plates and gems.

## Skeleton, size, seams
- Reference (read-only, for skeleton and size, not for looks): `game/characters/mage/gear/mage_female_*.fbx`.
  Same armature, bone names, scale, axes and origin. Every vertex weighted, at most 4 bones, weights add up to 1.
- 171.3 cm to the top of the hair without the tiara. The game shrinks her to 164 cm: do not scale anything yourself.
- The joints stay where the skeleton has them. Where a picture's limbs are longer, fit the drawing to the skeleton.
- Each piece includes the bare skin it covers. Players mix grade 0 and grade 1, so every mix must be closed:
  all pieces share the same body underneath, overlap by 2 to 3 cm, and have the same skin colour at the seam.
  Pants reach down to the knee under the boots (z 48 cm). Armor includes neck, upper arms, belly and back, down to z 100 cm.
- Skin base colour is defined once, in `blender/mage/head/skin.txt` (hex: base, shadow, light). Everybody reads it from there.

## Hands and staff
- The right hand is a closed fist round a straight grip 3.4 cm thick, the left hand is relaxed and slightly closed.
- Grip place and direction: where `mage_female_weapon_g1.fbx` passes through the right hand. The staff is weighted to `hand_r` only.
- Staff length 135 cm from tip to foot, the head about 32 cm of it. The grip is 60 cm above the foot and has the leather wrap.

## Triangles, at most
| Piece | LOD0 | LOD2 (by hand) |
|---|---|---|
| head (face, ears, neck top, hair) | 3500 | 160 |
| helm (tiara) | 300 | 60 |
| armor (with shoulders and cape) | 2800 | 190 |
| pants (with belt and skirt) | 2000 | 70 |
| gloves (both, with hands) | 1400 | 60 |
| boots (both) | 1400 | 70 |
| weapon (each staff) | 900 | 150 |

LOD1 is made at import. LOD2 uses the same texture and the same UV places.

## Textures
- One material and one texture per project, PNG, 1024 x 1024 at most (staffs 512 x 512). No embedded images in the FBX.
- It is drawn with smooth filtering and mipmaps: keep 8 px of painted colour around every UV island.
- Mirrored parts may share UVs, but nothing may look mirrored on the face or the front of the chest. The face and the front of the armor get the most space.
- Glow: a second PNG `<texture>_glow.png` of the same size, black, with only the gems white.

## Files, in the project's own folder
`<project>.blend`, `build.py` (makes everything again), the textures, and per piece `mage_female_<piece>_hq.fbx` and
`mage_female_<piece>_hq_lod2.fbx` (mesh and armature only). Names of pieces are in the prompt.

## Work fast: first version, then the user looks
- Build it once, export, make ONE picture sheet `sheet.png` (front, side, back, 3/4 in one image), look at it once.
  Fix only what is plainly broken (holes, missing or wrongly coloured parts), then stop and report. At most two renders.
- One short check in `build.py` itself, printed at export: triangles per piece, every vertex weighted, height.
- No other checks: no re-import of the FBX, no pose tests, no mixed-gear tests, no part by part comparison, no extra
  test scripts. The user judges the look and asks for corrections; the importer checks the rest.
- LOD2 can be rough. Do not polish it.

Write only in your own folder. No Unreal import, no edits to existing files, no commit.
Report in a few lines: triangle counts, the path of sheet.png, and anything you know is wrong.
