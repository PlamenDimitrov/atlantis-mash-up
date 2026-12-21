# Skills

Source files of skill art (models, effect textures, icons, their build scripts' output), one folder per skill, named by its code (for example `rifle_grenade/`). Nothing is here yet: the grenade's effects are drawn in code (`HeroFx.cpp`, `CombatOverlay.cpp`).

Rules and numbers are not here: see `architecture/game-mechanics/skills/README.md`. The numbers live in the server database.

## The four skills (`V18`)

| id | Skill | Class | Cooldown | Radius | Damage | How |
|---|---|---|---|---|---|---|
| 0 | Bloody Grenade | Rifle | 3 s | 2.45 tiles | flat 5000 | held button |
| 1 | Riptide Nova | Mage | 3 s | 3.67 tiles | 4 x damage roll | held button, water swirl 2 s |
| 2 | Drone Ripple | Medic | 3 s | 3.67 tiles | 3 x to monsters, heals heroes 3 x roll | held button; with no monster in reach, round the medic |
| 3 | Splash | Warrior | 1.5 s | 1.5 tiles, one tile ahead | 1.5 x | by itself with the normal attack |

The server keeps only the time a cooldown ends and checks it when the skill is used; it tells the player `SkillCooldown`, and the client draws what is left from the clock while painting. Skills do not miss.

