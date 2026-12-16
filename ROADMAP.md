# Roadmap: Atlantis MashUp

Top-down, MU-style mobile game in Unreal Engine 5.9. Work top to bottom. Tick a milestone only when its **Done when** line is true in a running build.

## M1. Repository and asset pipeline
- [x] Git repository with LFS, `.gitignore` and `.gitattributes`
- [x] Character check (Blender) and import check (Unreal) scripts in `game/unreal_export/`
- [x] Balance export script (Unreal DataTables to `balance-manager/`)
- **Done when:** a clean clone holds everything needed to build, check and export, and the repo is pushed.

## M2. One hero on one map
- [ ] Hero character imported with the workflow in `CLAUDE.md`, passing `check_imported_characters.py`
- [ ] Hero moves by tap or click on a flat test map with obstacles
- [ ] Camera follows the hero at a fixed angle with limited zoom
- **Done when:** the hero walks around the map and obstacles block it, in the editor and in a PIE run.

## M3. One monster
- [ ] One monster idles, notices the hero, chases, attacks and respawns
- [ ] Its stats are read from a DataTable
- **Done when:** the monster behaves as described and its stats change when the DataTable changes, without a code change.

## M4. Skills and balance loop
- [ ] Hero has at least one skill with cost and cooldown, stats in a DataTable
- [ ] Balance export runs and the numbers show in `balance-manager/`
- [ ] A balance change is committed with a `CHANGELOG.md` entry
- **Done when:** one balance change goes through the full loop (change, export, changelog, commit).

## M5. First Android build
- [ ] Mobile + Scalable settings, Android build runs on the test phone
- [ ] Measured frame rate on the slow test phone (target 30 FPS)
- **Done when:** the build runs on the slow test phone at the target frame rate.

## M6. Multiplayer (not decided)
- [ ] Choose the server and network stack (this is open; see `CLAUDE.md`)
- **Done when:** the server decides damage, drops and items, and two clients see each other.
