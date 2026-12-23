# Hero stats: where the points go

**Status: plan, 2026-12-22. Nothing under "Plan" is built.** The idea is the user's; every number marked *first guess* is Claude's proposal, to be tuned.

## The idea

1. **Items need agility.** Nobody can put everything in strength or energy: to wear his gear a hero needs some agility, and that gives him a safe attack speed. He never falls behind the game because of a bad choice.
2. **Agility is speed** for every hero: faster hits (Warrior, Rifle) and faster casts (Mage, Medic).
3. **The Rifle gains less speed from agility**, because agility is also his damage and he puts everything there.
4. **Strength gives health and regeneration**, and the Rifle gets the most of it. So he has a real choice: full damage, or some strength and a longer life.

## Today (built)

- 5 points a level, from level 2. A hero starts with 70 in his own attribute and 50 in the other two.
- Own attribute (Warrior strength, Rifle agility, Mage and Medic energy): +1 damage a point, physical for Warrior and Rifle, magic for Mage and Medic ([damage types](../damage-types/README.md)).
- Agility, every hero: +0.1 attack speed and +0.1 armor a point.
- Health is 1500 at every level. No attribute gives health. Regeneration is 2 % of health a second, only after 5 s without fighting; a kill heals 8 %.
- Items need nothing. Players cannot take points back (only the skill tree has a reset).

Two problems:

- **For Warrior, Mage and Medic agility is a waste until about level 200.** All points in damage is the best build, exactly what we want to avoid.
- **The Rifle gets damage, speed and armor from the same point.** At level 100 he deals 1.5 times the damage of the others, at level 400 about 2.6 times.

## Plan

### What a point gives (first guess)

| | Warrior | Rifle | Mage | Medic |
|---|---|---|---|---|
| Strength | +1 damage, +4 health | **+10 health, +0.1 health a second** | +5 health | +5 health |
| Agility | +0.2 speed, +0.1 armor | +1 damage, **+0.025 speed, +0.025 armor** | +0.2 speed, +0.1 armor | +0.2 speed, +0.1 armor |
| Energy | open | open | +1 damage | +1 damage |

- The Rifle's health a second **works during a fight**; the normal 2 % still waits for 5 quiet seconds.
- **Every level gives +20 health** to every hero. Without it damage grows and health does not, and high level heroes would kill each other in one or two hits.
- Speed from the skill tree is added on top.

### What items need (first guess)

`agility needed = start + share * points a hero has at the item's level`

| Item for level | Warrior, Mage, Medic (50 + 25 %) | Rifle (70 + 50 %) |
|---|---|---|
| 1 | 50 (nothing to do) | 70 (nothing to do) |
| 50 | 111 | 193 |
| 100 | 174 | 318 |
| 200 | 299 | 568 |
| 400 | 549 | 1068 |

- Grade 1 is a level 1 item, so it needs nothing. The levels of grade 2 and up are not decided.
- Armor and weapons use the same rule. No strength or energy need: one number is easy to understand on a phone.
- The Rifle's need only stops a build without damage. He is free to put up to half of his points in strength.

### Example builds

White grade 1 gear, no skill tree, damage before the monster's armor.

| Build | Level 100: speed, damage/s, health | Level 400: speed, damage/s, health |
|---|---|---|
| Warrior 75 % strength, 25 % agility | 125, 339, 4965 | 200, 1948, 15465 |
| Mage or Medic 75 % energy, 25 % agility | 125, 339, 3480 | 200, 1948, 9480 |
| **Rifle, full damage** (all agility) | 112, **393**, 3480 | 150, **1929**, 9480 |
| **Rifle, balanced** (75 % agility, 25 % strength) | 109, 297, **4718** | 137, 1340, **14468** |
| Rifle, tough (half and half) | 106, 207, 5955 | 125, 829, 19455 |

What it shows:

- **Both Rifle builds are worth it.** Balanced has about 25 to 30 % less damage and 35 to 55 % more health, and damage times health is nearly equal (within 6 %). On top he heals 12 health a second in battle at level 100, 50 at level 400. Half and half is weaker on paper; it is for players who want to survive.
- **25 % agility is a safe build.** Below level 100 it costs up to 11 % damage, from about level 120 it is better than all damage, and at level 400 it deals 1.5 times as much. The best possible split is never more than 5 % better than 25 % from level 100 on.
- The Rifle keeps his range and his revolver, which are not in the table. Check him first when we tune.

## What must come with it

1. **A reset of the points for players** (gold, like the skill tree's 500). Without it a hero who spent his points wrong could never wear the next grade.
2. **Pieces already worn stay on** when the rule arrives. The rule is checked only when something is put on. After a reset, pieces he no longer has the agility for go to the backpack.
3. **Monsters that hurt.** Normal monsters hit for 5 to 32 and a hero has 1500 health. As long as nothing threatens him, health is worth nothing and every Rifle goes full damage. More monster damage, or PvP, has to come together with strength's reward.
4. **Show it:** the item window says "Needs 174 agility", red when he has less; the stats window shows what the next point gives. An "Auto" button that spends points on the safe build would help new players.

## Order of work

- [ ] Player reset of attribute points
- [ ] New numbers per class (`HeroStore.SELECT`), health a level and a strength point, Rifle's regeneration in battle (`World`)
- [ ] `item.need_agility`, checked in `ItemService.equip`, "Equip best" and the admin page
- [ ] Item and stats windows
- [ ] Monster damage by level
- [ ] Play each class at two or three levels and tune

**Done when** a full damage Rifle and a balanced one can both farm the camp of their level, and an all-strength Warrior cannot wear gear above his agility.

## Open decisions

- What strength is worth to a Warrior: he gets health for free with his damage. +4 is low on purpose, but he is still the toughest hero.
- What energy does for Warrior and Rifle (mana, once skills cost mana).
- A highest attack speed. The table reaches 200 before the skill tree; phase 1 goes to level 700 ([leveling](../leveling/README.md)).

## References

The principle is common: in MU Online items need strength and agility and agility gives attack speed at a different rate for each class; in Dota 2 strength gives health and regeneration and agility gives speed and armor. That is general knowledge: the workbench database has no item requirements and no reliable stat growth for these games, so our numbers are our own.
