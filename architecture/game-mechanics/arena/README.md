# Arena EXP (Arena of Zeus)

One private run for 1 to 3 heroes of the same 50 levels (0-49, 50-99 ... 700-750), any time of the day. Button EVENTS left of the minimap: a window with a tab for each event (`ArenaMenu.cpp`, pictures in `game/ui/events/`).

| Step | Now |
|---|---|
| Lobby | 90 s, or 5 s once three are in |
| Waves | 10 x 60 s, each 6 % stronger; 6 to 12 monsters around each hero (more in high arenas); elites from wave 3 |
| Bosses | one for each hero, 120 s |
| Result | 15 s, then everyone goes back to where he entered |
| Experience | x15 alone, x16 for two, x17 for three, shared evenly; every kill counts for all |

- **Numbers:** `game.arena.*` settings and `Arena.java`. The runs are played in `World.java` ("the arena"). All first guesses, to be tuned.
- **Monsters** are the kinds of our maps nearest to the hero's level, with their numbers moved to his level. They drop as usual, but do not come back.
- **Experience** of a kill is the part of a level the kind gives at home, times the arena's. Today, above level 85, that is half a level for each normal kill alone: **no entry limit yet, the real exp curve is open.**
- **Map ids:** each run has its own from 100 to 149, so nobody sees another run. All share `game/maps/skyarena/walkmap.bin` and the level `L_SkyArena`. The database never stores such an id: a hero in a run is saved where he entered.
- A killed hero is back at his start at once. After a lost connection he has 60 s to come back into the run.
- **Messages:** `ArenaAsk` and `ArenaState`, sent only on a change; the game counts the seconds itself (`ArenaMenu.cpp`).
- **Level:** two large islands and one bridge; the three heroes start side by side on the first, Zeus stands on the second. `build_sky_arena.py`, `export_sky_arena.py`, `import_sky_arena.py`, `paint_sky_arena.py` (big map). Clouds and lightning move in their materials, nothing ticks. When the islands move, change `Arena.STARTS` too.
