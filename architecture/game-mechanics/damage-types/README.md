# Damage types

**Status: decided by the user 2026-12-23. Normal damage (physical and magic), its range and the chances of Double, True Strike and Fatal are built. Poison is dealt by monsters' spells (burns and wounds use it too); Pure has its look, but nothing deals it yet. True Strike has no effect yet.**

## Two top categories

| | Normal damage | Pure damage |
|---|---|---|
| Works against | monsters and heroes (PvE and PvP) | **heroes only (PvP)**, and shown only then |
| Armor | reduced by armor, magic armor and other reductions | **goes through all of it** |
| When | every hit | every hit on a hero, beside the normal damage |
| Double, True Strike, Fatal | **can trigger** | never |
| How to raise it | main attribute, weapon, set bonus, upgrades | **not planned yet**; meant for heroes built for PvP |

**One hit on a hero shows two numbers:** its normal damage and its pure damage. A hit on a monster shows one.

## Normal damage: physical or magic

| Hero | Deals | Main attribute | Reduced by |
|---|---|---|---|
| Warrior | physical | strength, +1 a point | armor |
| Rifle | physical | agility, +1 a point | armor |
| Mage | magic | energy, +1 a point | magic armor |
| Medic (drone and Skeleton Archer too) | magic | energy, +1 a point | magic armor |

- Only the hero's own attribute raises his damage.
- **A range, not one number:** the lowest hit is 83.5 % of the highest, for example 16,700 to 20,000.
- `damage = roll in the range * 100 / (100 + armor)`, then Double, True Strike or Fatal.
- `mob.magic_armor` equals `mob.armor` for every monster today, so both kinds are equally strong. Change it to make a monster weak or tough against magic.
- Heroes have one armor for everything until PvP or magic monsters come.

## Chances: Double, True Strike, Fatal

- **Every hero starts with 0 % of each** and gains them over time from items and the game. The sources are not designed yet; the skill tree is a placeholder and does not count.
- One hit is at most one of them.
- The stats window shows what the hero has gained. For tests, set them on the hero in the admin page.

| Kind | Rule | Colour | Number on the screen |
|---|---|---|---|
| Normal | x1 | warm yellow `#FFE066` | medium, no border, soft shadow |
| Double | x2 | ice blue `#38F2FF` | larger, crisp outline |
| True Strike | **not decided** | silver white `#F4F8FF` (our proposal) | larger, steel blue outline |
| Fatal | x3 | orange red `#FF3B30`, gold edge `#FFB703` | largest, punches in, sparks |
| Poison | small ticks over time | venom green `#7CFF3B` | small, with a drop |
| Pure | heroes only, ignores armor | violet `#E056FD` | in brackets: ‹1,250›, beside the normal number |

What the player takes from monsters stays red, a heal green, a miss grey.

## In the code

- Server: `DamageKind.java`; `blow` and `guard` in `World.java`; `mob.magic_armor` and `hero.double_chance`, `true_strike_chance`, `fatal_chance` (hundredths of a percent, `V48`). `Damage` carries `kind`, and `amount` is 32 bits (above 65,535 it was wrong before).
- Game: `DamageArt.h`; stats window `FPlayerHud::BuildStatsWindow`. `Atlantis.BagShot` draws every kind in its test picture.
- Admin page: About, "Damage types".

## Open

- [ ] How a hero gets pure damage.
- [ ] What poisons, how strong and how long.
- [ ] Magic armor for heroes, and monsters that deal magic damage.
- [ ] What True Strike does.
- [ ] Which items and events give the chances, and their caps.
