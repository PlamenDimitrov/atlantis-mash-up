# CLAUDE.md

Guidance for Claude Code in this workspace. Read this before changing anything.

## What this project is

**Atlantis MashUp**: a top-down, MU-style mobile game. This folder is the whole workspace, not a single codebase. It holds:

| Path | What it is | Status |
|---|---|---|
| `unreal/AtlantisMashUp/` | Unreal Engine 5.9 project (Top Down template base) | Active. Newest work. |
| `game/characters/<name>/` | Blender sources (`.blend`) and exported FBX for the hero characters (rifle, warrior, mage, medic; male and female variants, LOD0/1/2) | Active |
| `game/unreal_export/` | Python scripts: Blender model builds and checks, Unreal level and export jobs | Active |
| `game/props/<name>/` | Exported FBX and palette of map props (for example `edelweiss`) | Active |
| `unreal-mcp/` | How to drive the open editor through MCP (`README.md`), the client, and the event-driven rule (`EVENT_DRIVEN.md`) | Active |
| `architecture/` | Game architecture rules, grouped in `game-mechanics/`, `server/`, `optimizations/` and a few single documents (index and the rule for new groups: `architecture/README.md`). **Read `architecture/game-mechanics/movement/` before touching movement, `architecture/optimizations/graphics/` before touching LODs, shadows or effects, `architecture/server/communication/` before touching network code, and `architecture/game-mechanics/items/` before touching items, gear or hero stats.** The game is strictly server authoritative and optimised for low traffic | Active |
| `bugs/` | Open bugs that are not fixed or not yet understood, one subfolder per bug with a `README.md` (symptoms, reports, what we know, what to capture next time). **Read the bug's folder before touching the code it names, and add a new report there when it happens again.** Currently: `bugs/move-loop/` | Active |
| `server/` | Backend (`backend/`, Java 25 + Spring Boot) and admin page (`admin-ui/`, Angular). How to run, plan and stack: `server/README.md` | Active: admin part built, game server planned |
| `wsm/` | Windows Server Manager (C#, tray program): LAN gateway for the game, phones over ADB, server start/stop. Controlled from the admin Network tab. Read `wsm/README.md` | Active |
| `game/maps/<map>/` | The "high level idea" pictures of the maps, and their walk maps (`walkmap.bin`, from `build_walkmap.py`). `watercity1` and `watercity2` are the underwater maps (server map ids 2 and 4). Read `architecture/game-mechanics/movement/` ("Walk maps and zones") first | Active |
| `arpg-design-workbench/` | Our **reference for balancing the game and for deciding which items to create**. An Angular app with a SQLite database (`server/data/workbench.db`) holding the data of multiple reference games (heroes, items, damage, options, notes), so our own style can be derived from and inspired by their balances. Run: see its `README.md`. Query the database directly when planning items or balance | Active |
| `example lua/` | Reference Lua corpus from MU Immortal (1,477 files). Read-only reference for gameplay behaviour. | Reference only, never edit |
| `research/`, `TASKS.md`, `unreal-instructions.txt` | Planning notes and the task checklist | Reference |

The root is a **git repository** pushed to `https://github.com/PlamenDimitrov/atlantis-mash-up.git` (branch `main`). Git LFS tracks `.blend`, `.fbx`, `.uasset`, `.umap`, `.uexp`, `.ubulk` and image/audio files (see `.gitattributes`).

Kept out of the repo on purpose (see `.gitignore`): `research/`, `TASKS.md` (superseded by `ROADMAP.md`), `unreal-instructions.txt`, `example lua/`, and Unreal's generated folders. Keep them locally, but do not commit them unless the user asks.

## Stack (decided)

- **Client engine: Unreal Engine 5.9** (launcher build, changelist 61469031). Install: `D:\Program Files\Unreal data\UE_5.9`.
- **Target platform: mobile (Android first), top-down MU-style.** Use Unreal's Mobile + Scalable settings and LODs; measure on a slow test phone, not the PC.
- **Character pipeline: Blender 5.3 → FBX → Unreal skeletal meshes** (see workflow below).
- **Balance reference: `arpg-design-workbench/`** (reference games' heroes and items in SQLite). The old `balance-manager/` page was removed on 2026-12-19; the workbench covers it.
- **Server: Java + Spring Boot, TCP only (secure WebSocket) for game traffic, HTTPS for login** (decided 2026-12-23; UDP still runs today and is removed after a phone test, see `architecture/optimizations-v2/` phase 3; build no new UDP parts). The rest of the stack is proposed in `server/README.md`; ask before settling its open decisions. The Godot client plan in `TASKS.md` and `research/` is **superseded**.

Stale docs: `TASKS.md` and `research/` still describe the Godot plan. Do not update them without asking.

## Unreal project rules

- The Unreal project holds **engine work only**: levels, materials, imported assets, Blueprints, data tables, and the C++ module in `Source/`.
- Do not put Blender files, FBX sources or scripts in the Unreal project. Character files stay in `game/characters/<name>/`.
- Character import settings (from the README workflow): Import as skeletal mesh **yes**; Import materials **no**; Import textures **no**; Import animations **no** unless intentionally importing an animation. Assign materials in Unreal afterwards. Import into `/Game/Characters/<Name>/`.
- Import one character at a time and look at it in the editor before starting the next.
- Save the level after each change.
- Engine: 5.9.0 at `D:\Program Files\Unreal data\UE_5.9`. Project file: `unreal/AtlantisMashUp/AtlantisMashUp.uproject`.
- **Unreal MCP** (`unreal-mcp`, `http://127.0.0.1:8000/mcp`) works only when the editor is open with this project and `ModelContextProtocol.StartServer` has been run. Tools act on whichever project is open, so confirm the project first. Its first call should be read-only (list toolsets). Do not change content unless the user asks.
- Batch jobs (imports, checks, exports) go through the command line: `UnrealEditor-Cmd.exe` with `-ExecutePythonScript=`. The scripts are in `game/unreal_export/`:
  - `check_imported_characters.py`: checks every skeletal mesh under `/Game/Characters` (3 LODs, LOD ratios, ≤ 2 materials). **Optional, off for now.** The user tests models manually. Run it only for final, important models during fine-tuning.
  - `export_datatables_to_balance.py`: wrote DataTables to the removed `balance-manager/`. **Outdated**: it has no target until the workbench takes our own balance data.
- Do not run Unreal builds or packaging while the editor is open (the MCP plugin is reported to break cook).
- The Unreal MCP is **read-only by default**: listing, inspecting and reading. Anything that changes content needs the user's go-ahead first.

### Live editor workflow (preferred when the editor is open)

Use this so the editor does not have to be closed and relaunched for every change.

1. The user opens the project in the Unreal editor. The MCP server listens on `http://127.0.0.1:8000/mcp` (check with `netstat -ano | findstr :8000`).
2. Start a session: POST `initialize` (protocolVersion `2025-06-18`), keep the `Mcp-Session-Id` header, then send `notifications/initialized`. Every later request sends that session id and `MCP-Protocol-Version: 2025-06-18`.
3. Call tools with `tools/call`. Native editor tools (not Python) are called as `call_tool` with `toolset_name`, `tool_name` and `arguments`. Useful ones:
   - `EditorToolset.LevelToolset`: `GetCurrentLevel`, `LoadLevel`, `SaveCurrentLevel`, `SaveActor`, `RemoveFromScene`, `ReplaceActorsWithAsset`.
   - `EditorToolset.ActorToolset`, `EditorToolset.AssetToolset`, `BlueprintToolsets.BlueprintToolset`: actors, assets, blueprint edits.
4. **Before any write:** `GetCurrentLevel`. If the level is `/Temp/Untitled_*` or another level than the one to edit, ask the user before `LoadLevel`, because loading closes the open level and any unsaved work in it is lost.
5. Save with `SaveCurrentLevel` after each approved change, then read back to confirm.
6. **Fallback:** when the editor is closed, use the headless `UnrealEditor-Cmd.exe` scripts in `game/unreal_export/`. A headless save fails while the editor holds the map file (Windows error 32), so never save headless while the editor is open.
7. Never kill the Unreal process to free a file.

### Restarting the editor for a C++ change (agreed December 2026)

Claude may close, build and reopen the editor itself. This is the one exception to "never touch the editor process", and it is a **normal quit, never a process kill**.

1. **Prefer Live Coding** (`LiveCoding.Compile`, Play stopped) for changes that add no new members and no reflected types. Only when it cannot do the change, restart.
2. **Ask before each restart**, in one line: "restart now?" The user answers **restart now**, or **gather more features** (batch more C++ work first; restarting is slow, and risky changes are better tested together), or **test more** first.
3. On "restart now": save the open level and changed assets through MCP; stop Play first if it is running (only the running game is lost); send the editor a normal quit (File > Exit equivalent, console `QUIT_EDITOR`). If a "save changes?" dialog appears, stop and ask the user.
4. Wait until `UnrealEditor.exe` is gone from `tasklist` (30 to 60 s). Never kill it.
5. Run the build command (see the build line in this file's memory/notes: `Build.bat AtlantisMashUpEditor Win64 Development -Project=... -WaitMutex`) and report errors.
6. Reopen by starting `unreal/AtlantisMashUp/AtlantisMashUp.uproject` directly (no Epic launcher), wait for port 8000, and run `ModelContextProtocol.StartServer` if it is not listening.

## Character model workflow (must follow)

This workflow exists because an earlier dwarf import used about 4.2 GB of 5 GB video memory and crashed the editor (embedded full-size textures, a 175k-triangle mesh, 496 mesh parts).

1. **Blender source**: `game\characters\<name>\<name>.blend`. Textures unpacked (no embedded images), 1024 px or smaller. Remove ground slabs, bases and props.
2. **Check (optional for now)**: the user tests models manually. Run the Blender check below only for final, important models during fine-tuning. Skip it for work-in-progress models.
   Without saving the `.blend`:
   ```
   "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b "game\characters\<name>\<name>.blend" --python game\unreal_export\export_for_unreal.py -- --check-only
   ```
   Export only if it prints `PASS`, then:
   ```
   "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b "game\characters\<name>\<name>.blend" --python game\unreal_export\export_for_unreal.py -- --out game\characters\<name>\SK_<Name>.fbx
   ```
   Flags: `--max-tris` (default 20000), `--max-tex` (default 1024), `--check-only`.
3. **Limits**: triangles per LOD and per piece are in `architecture/optimizations/graphics/README.md` ("Model boundaries for every hero"). Textures 1024 px (512 px for small parts); 1-2 materials per character.
4. **LODs**: built in the build scripts and imported (`architecture/optimizations/graphics/hand-made-lods.md`). Screen-size thresholds about 0.5 (LOD1) and 0.25 (LOD2). Set a cull distance for distant monsters and players.
5. If the editor reports "Out of video memory", stop and restart the editor before continuing.

When a check is run and fails, do not bypass it. The script refuses to export a model that fails, and that is intended.

### Scripted models (current way for the Rifle hero and props)

**New HD models** follow `architecture/optimizations/graphics/hd-workflow.md`: a separate Blender agent builds in `tmp/`, Claude writes its prompt and only imports the result.

- `game/unreal_export/build_rifle_male.py` builds the Rifle hero, its 3 LODs, its animation clips and its one-material palette texture. `build_edelweiss.py` builds the flower. Change the script and re-run it; do not hand-edit its output.
- Render a preview of new poses or shapes before importing, then check in Play.
- LODs made by the script are imported from FBX into the skeletal mesh instead of being generated in the editor. Screen-size thresholds and cull distance are **not set or checked yet**.
- The LOD2 and crowd limits are in `architecture/optimizations/graphics/README.md` ("Model boundaries for every hero"), not tested yet with 40 heroes.
- Palette textures: nearest filtering, no mipmaps.

### Mobs

12 Land City monsters (10 on Manny's skeleton, 2 on `SK_Quadruped`) are built by `build_mobs.py` / `build_beasts.py`, animated by `mob_clips.py`. Their current painted models are in `blender/mobs/`, imported by `import_painted_mobs.py` (do not run the old `import_mobs.py`). Read `architecture/game-mechanics/mobs/` first.

### Map props

1. A build script in `game/unreal_export/`, output in `game/props/<name>/`.
2. One material, a few hundred triangles; import into `/Game/Props/<Name>/`.
3. Place repeated copies of the one mesh. Decorations get `NoCollision` and do not affect navigation.

## Balance and items: the design workbench

- `arpg-design-workbench/` is where we look before deciding **what items to create and how to balance them**. It stores several reference games (Diablo II: Resurrected, Path of Exile, Diablo Immortal and any added later) with their heroes and items, so we can compare their numbers and build our own style inspired by them rather than copying one game.
- Before adding or changing items, gear grades, damage or hero stats, query the workbench database (`arpg-design-workbench/server/data/workbench.db`, tables `games`, `heroes`, `items`) and say which reference informed the choice. See `architecture/game-mechanics/items/` for what the game already has.
- The reference data is research, not our balance. Our own numbers live in the game (server item table, hero stats, Unreal data) and are documented in `architecture/game-mechanics/items/`.
- Do not recreate a separate balance page; add what is missing to the workbench. The workbench is plain Angular plus SQLite: keep its data in the database, not scattered files.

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

- Commit message style: short imperative summary. Balance commits use `Balance: <item> <old> -> <new>` and say in the body which reference game or reason it follows.
- End commit messages with a `Co-Authored-By:` line naming the Claude model that made the commit, for example `Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>`.

## Milestones

The working checklist is `ROADMAP.md`. Tick a milestone only when its **Done when** line is true in a running build.

## Known gaps

- No single build command for the game. Unreal is built and run from the editor; the checks are optional for now (the user tests manually); run them for final models only. 
- The Android build is planned early (roadmap M5). The Android SDK is installed under `%LOCALAPPDATA%\Android\Sdk`, but `ANDROID_HOME` is not set in the shell.
- The server has the admin part, login and movement, on localhost only and without encryption. Other heroes are visible and bots wander (managed on the admin page). Combat is not built.
- The Unreal project has a C++ module (`Source/AtlantisMashUp`): debug login panel and server link. Compile it with the editor closed. `GameProtocol.h` and `Protocol.java` are generated from `server/protocol/messages.json`; do not edit them by hand.
