# HD graphics workflow

The agreed way to make new HD models (first used December 2026 for the G1 water rifle: better result, far fewer tokens). Triangle budgets: [README.md](README.md). Background research: [end-to-end-hd-modeling](../../end-to-end-hd-modeling/README.md).

## Steps

1. **The user says exactly what they want**, with a reference picture in `game/inspiring images/`.
2. **Claude writes a short prompt** for a separate Blender agent (template below).
3. **That agent works alone** in `tmp/<item-name>/` until its renders match the reference.
4. **The user looks at the renders** and asks for the import.
5. **Claude only fits and imports**: a small fit script in `game/unreal_export/` (example: `fit_rifle_water_gun.py`) writes the FBX and palette to `game/characters/<hero>/gear/`, then imports them. Claude does not remodel; fixes go back to the Blender agent.
6. **The user checks it in Play** with Model detail on High.

`tmp/` is not in git. The exported FBX and palette are kept; the master `.blend` is lost with `tmp/` unless it is moved under `game/characters/<hero>/`.

## Prompt template

```text
Read CLAUDE.md. Create a Blender project "<item-name>" for <hero> <grade> <item>.
Reference: game/inspiring images/<file>. Match its shapes and proportions: <the parts that matter>.
Stay in the game's low-poly palette style (see <existing build script>).
Work in tmp/<item-name>/ only: <item-name>.blend (master, one named object per part), palette.png
(one material, glow parts marked), build.py (LOD0/1/2 FBX, LOD2 by hand; budgets <n>/<n>/<n>),
renders of side, top, front and 3/4 views for the master and every LOD.
Axes, origin and size: <for example barrel along -Y, Z up, origin at the grip, 1.1 m>.
Compare renders with the reference and fix, at least two passes. No Unreal import, no edits to
existing files, no commit. Report triangle counts, render paths and what does not match.
```
