# Atlantis MashUp

A top-down MU-style mobile game built in Unreal Engine 5.9, with characters modelled in Blender.

## Folder layout

| Path | What it holds |
|---|---|
| `unreal\AtlantisMashUp\` | The Unreal project. Engine work only: levels, materials, imported assets. |
| `game\characters\rifle\` | Rifle hero: Blender source (`.blend`) and exported FBX |
| `game\characters\warrior\` | Warrior hero: Blender source and exported FBX |
| `game\characters\mage\` | Mage hero: Blender source and exported FBX |
| `game\characters\medic\` | Medic hero: Blender source and exported FBX |
| `game\unreal_export\export_for_unreal.py` | Blender script that checks a model against the budget and exports it |
| `game\unreal_export\build_*.py` | Blender scripts that build the Rifle hero and props |
| `game\props\<name>\` | Map props, for example the Edelweiss flower |
| `unreal-mcp\` | Working with the open Unreal editor through MCP, and the event-driven rule |
| `architecture\` | Architecture rules, starting with server-authoritative grid movement |
| `research\`, `TASKS.md` | Planning and research notes (local only) |

Keep all model files (source and export) in `game\characters\<name>\`. Do not put Blender files in the Unreal project.

## City NPCs

Edit Commander Kaelen and the Vault Keeper in [game/characters/npc](game/characters/npc). Export the edited model as FBX and reimport the matching static mesh in Unreal under `/Game/Characters/NPC`. The models are editable static meshes with separate parts in Blender.

`CityNpc` is placeable in Unreal and exposes its model, name, and dialogue. Each city receives a keeper at its registered tile. A placed NPC with the same keeper ID replaces the automatic one. Keep the replacement near that tile so server-side vault access still works. Commander Kaelen uses ID 0, the Land City keeper uses ID 1, and the Water City I keeper uses ID 2.

## Character model workflow

Follow these steps for each character. They exist because the first dwarf import used up all the video memory and crashed the Unreal editor.

### 1. Model in Blender

- Keep the source in `game\characters\<name>\<name>.blend`.
- Unpack all textures (no embedded images) and keep them at 1024 px or smaller.
- Remove any ground slabs, base plates or props that are not part of the character.

### 2. Check and export

Run the check first. It joins all mesh objects, removes loose geometry, triangulates, and reports problems. It does not save the `.blend`.

```bat
"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b "game\characters\rifle\rifle.blend" --python game\unreal_export\export_for_unreal.py -- --check-only
```

If it prints `PASS`, export the FBX:

```bat
"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b "game\characters\rifle\rifle.blend" --python game\unreal_export\export_for_unreal.py -- --out game\characters\rifle\SK_Rifle.fbx
```

Optional flags:

| Flag | Default | Meaning |
|---|---|---|
| `--max-tris` | `20000` | Triangle budget for LOD0 |
| `--max-tex` | `1024` | Largest allowed texture side in pixels |
| `--check-only` | off | Report only, no export |

If it prints `FAIL`, fix the listed problem and run the check again. The script will not export a model that fails.

### 3. Budgets

| Item | Limit |
|---|---|
| LOD0 triangles (hero) | 15k–20k |
| LOD1 triangles | about 40–50% of LOD0 |
| LOD2 triangles | about 20–25% of LOD0 |
| Texture size | 1024 px (512 px for small parts) |
| Materials per character | 1–2 |

### 4. Import into Unreal

Import one character at a time, with these settings:

- **Import as skeletal mesh**: yes
- **Import materials**: no
- **Import textures**: no
- **Import animations**: no (unless the file contains an animation you are importing on purpose)

Put the result in `/Game/Characters/<Name>/`. Then assign materials in Unreal.

### 5. Before each import

- Close the browser and other GPU-heavy apps.
- Import one model, check the result, then start the next one.
- If the editor warns about video memory or a log shows a "Out of video memory" error, stop and restart the editor before continuing.

### 6. LODs

- Generate LOD1 and LOD2 in the Skeletal Mesh Editor (50% and 25%).
- Set screen-size thresholds about 0.5 for LOD1 and 0.25 for LOD2, then check them in the top-down camera.
- Set a cull distance for distant monsters and other players.

## Unreal rules

- The Unreal project holds engine work only. Do not create character folders or models directly in the Unreal project unless the workflow above says so.
- Character import settings: see step 4.
- Save the level after each change.

## Memory notes

- The dwarf import crashed Unreal at about 4.2 GB of video memory used out of a 5 GB budget. Causes: embedded full-size textures, a 175k-triangle mesh, and 496 separate mesh parts.
- The check script blocks the first two; step 5 covers the third.
