# CLAUDE.md

Guidance for Claude Code in this workspace. Read this before changing anything.

## What this project is

**Atlantis MashUp**: a top-down, MU-style mobile game. This folder is the whole workspace, not a single codebase. It holds:

| Path | What it is | Status |
|---|---|---|
| `unreal/AtlantisMashUp/` | Unreal Engine 5.9 project (Top Down template base) | Active. Newest work. |
| `game/characters/<name>/` | Blender sources (`.blend`) and exported FBX for the hero characters (rifle, warrior, mage, medic; male and female variants, LOD0/1/2) | Active |
| `game/unreal_export/` | Python scripts run by Blender to check and export character models | Active |
| `balance-manager/` | Static HTML/JS page for viewing balance tables, event logs and the changelog. No build. | Active |
| `example lua/` | Reference Lua corpus from MU Immortal (1,477 files). Read-only reference for gameplay behaviour. | Reference only, never edit |
| `research/`, `TASKS.md`, `unreal-instructions.txt` | Planning notes and the task checklist | Reference |

The root is a **git repository** pushed to `https://github.com/PlamenDimitrov/atlantis-mash-up.git` (branch `main`). Git LFS tracks `.blend`, `.fbx`, `.uasset`, `.umap`, `.uexp`, `.ubulk` and image/audio files (see `.gitattributes`).

Kept out of the repo on purpose (see `.gitignore`): `research/`, `TASKS.md` (superseded by `ROADMAP.md`), `unreal-instructions.txt`, `example lua/`, and Unreal's generated folders. Keep them locally, but do not commit them unless the user asks.

## Stack (decided)

- **Client engine: Unreal Engine 5.9** (launcher build, changelist 61469031). Install: `D:\Program Files\Unreal data\UE_5.9`.
- **Target platform: mobile (Android first), top-down MU-style.** Use Unreal's Mobile + Scalable settings and LODs; measure on a slow test phone, not the PC.
- **Character pipeline: Blender 5.3 → FBX → Unreal skeletal meshes** (see workflow below).
- **Balance tooling: Unreal DataTables exported as JSON/CSV → `balance-manager/`** (static page).
- **Server and networking: not decided.** `README.md` and `unreal-instructions.txt` say a network client and server come later (step 9). The Godot 4 / Java 25 / Spring / Protobuf plan in `TASKS.md` and `research/` is **superseded** for the client. Do not build against it unless the user revives it. Ask before choosing a server stack.

Stale docs: `TASKS.md` and `research/` still describe the Godot plan. Do not update them without asking.

## Unreal project rules

- The Unreal project holds **engine work only**: levels, materials, imported assets, Blueprints, data tables.
- Do not put Blender files, FBX sources or scripts in the Unreal project. Character files stay in `game/characters/<name>/`.
- Character import settings (from the README workflow): Import as skeletal mesh **yes**; Import materials **no**; Import textures **no**; Import animations **no** unless intentionally importing an animation. Assign materials in Unreal afterwards. Import into `/Game/Characters/<Name>/`.
- Import one character at a time and check it before starting the next.
- Save the level after each change.
- Engine: 5.9.0 at `D:\Program Files\Unreal data\UE_5.9`. Project file: `unreal/AtlantisMashUp/AtlantisMashUp.uproject`.
- **Unreal MCP** (`unreal-mcp`, `http://127.0.0.1:8000/mcp`) works only when the editor is open with this project and `ModelContextProtocol.StartServer` has been run. Tools act on whichever project is open, so confirm the project first. Its first call should be read-only (list toolsets). Do not change content unless the user asks.
- Batch jobs (imports, checks, exports) go through the command line: `UnrealEditor-Cmd.exe` with `-ExecutePythonScript=`. The scripts are in `game/unreal_export/`:
  - `check_imported_characters.py`: checks every skeletal mesh under `/Game/Characters` (3 LODs, LOD0 ≤ 20k tris, LOD ratios, ≤ 2 materials). Run it after each character import.
  - `export_datatables_to_balance.py`: exports every DataTable under `/Game` to `balance-manager/data/balance/<name>.json` and adds it to `manifest.json`. Run it after any balance change, then follow the balance steps below.
- Do not run Unreal builds or packaging while the editor is open (the MCP plugin is reported to break cook).
- The Unreal MCP is **read-only by default**: listing, inspecting and reading. Anything that changes content needs the user's go-ahead first.

## Character model workflow (must follow)

This workflow exists because an earlier dwarf import used about 4.2 GB of 5 GB video memory and crashed the editor (embedded full-size textures, a 175k-triangle mesh, 496 mesh parts).

1. **Blender source**: `game\characters\<name>\<name>.blend`. Textures unpacked (no embedded images), 1024 px or smaller. Remove ground slabs, bases and props.
2. **Check first**, without saving the `.blend`:
   ```
   "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b "game\characters\<name>\<name>.blend" --python game\unreal_export\export_for_unreal.py -- --check-only
   ```
   Export only if it prints `PASS`, then:
   ```
   "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b "game\characters\<name>\<name>.blend" --python game\unreal_export\export_for_unreal.py -- --out game\characters\<name>\SK_<Name>.fbx
   ```
   Flags: `--max-tris` (default 20000), `--max-tex` (default 1024), `--check-only`.
3. **Budgets**: LOD0 15k-20k triangles (hero); LOD1 about 40-50% of LOD0; LOD2 about 20-25%; textures 1024 px (512 px for small parts); 1-2 materials per character.
4. **LODs** in the Skeletal Mesh Editor: LOD1 at 50%, LOD2 at 25%. Screen-size thresholds about 0.5 (LOD1) and 0.25 (LOD2). Set a cull distance for distant monsters and players.
5. If the editor reports "Out of video memory", stop and restart the editor before continuing.

Never fix a failing check by bypassing it. The script refuses to export a model that fails, and that is intended.

## Balance manager and balance data

- `balance-manager/data/` holds balance tables (`balance/*.json` from Unreal DataTable "Export as JSON", `balance/*.csv` from "Export as CSV") and event logs (`logs/<map>.jsonl`, one JSON event per line, plus `global.jsonl`).
- **Current data is sample data.** Do not treat its numbers as real balance. Replace only when the user provides real exports.
- `balance-manager/data/manifest.json` must be kept in step when files are added or removed (needed for the local-server mode).
- **Every balance change** needs three things together: the number change in Unreal (re-export the DataTable into `data/balance/`), a new entry at the top of `balance-manager/data/CHANGELOG.md` (what changed, why, what to expect in the logs), and a commit message in the form `Balance: FlameBurst 240 -> 210`.
- Changelog entries are newest first, with a version and date heading (e.g. `## 2026-12-15 · v0.3`).
- The page is plain HTML/CSS/JS. Keep it that way: no build step, no install, no network calls. It reads only the folder the user picks.

## Documentation rules

- `ROADMAP.md` is the working checklist. `TASKS.md` is the old Godot-era list and is not used.
- Research docs (`research/`) are background and local-only. Do not rewrite them to fit a change; add a note or ask.
- Balance and changelog text is written for the team: say what changed and why.

## Working rules for this workspace

- Keep the `example lua/` corpus unchanged. It is reference material from another game.
- Do not create new top-level folders without asking.
- Put new character work under `game/characters/<name>/`, never in `unreal/`.
- Before any destructive or hard-to-reverse change (deleting `.blend` or `.fbx` files, overwriting Unreal content, large `.uasset` moves), confirm with the user.
- Blender and Unreal are heavy programs. Close the browser and other GPU-heavy apps before importing (per the workflow above).
- Paths in this Windows environment use backslashes in commands; the `.bat` examples above assume the repository root as the working directory.

## Commits

- Commit message style: short imperative summary. Balance commits use `Balance: <item> <old> -> <new>` and must include the matching `CHANGELOG.md` entry.
- End commit messages with `Co-Authored-By: Claude Haiku 5.5 <noreply@anthropic.com>` when Claude makes the commit.

## Milestones

The working checklist is `ROADMAP.md`. Tick a milestone only when its **Done when** line is true in a running build.

## Known gaps

- No single build command for the game. Unreal is built and run from the editor; the Blender check and the two Unreal scripts are the only automated checks.
- The Android build is planned early (roadmap M5). The Android SDK is installed under `%LOCALAPPDATA%\Android\Sdk`, but `ANDROID_HOME` is not set in the shell.
- No server or networking stack is chosen yet.
