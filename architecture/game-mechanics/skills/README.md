# Skills

The server decides everything about a skill: who has it, whether it can be cast, what it hits.

## Automatic offense and manual abilities

- The player chooses a target by attacking it. Basic attacks and automatic abilities follow that target while it is valid. Each action checks its own cooldown and range on the server. An out-of-range action stays ready. Stopping the attack or losing the target ends automatic offense until the player attacks again.
- **A hero does one thing at a time (user's rule, 2026-12-22):** a hit, a shot and a spell each take his turn, never two together. A turn lasts `1600 ms * 100 / attack speed` (`World.swing`, `Session.nextAttack`), so attack speed is how fast the Warrior and Rifle strike and how fast the Mage and Medic cast; the cast time itself (300 ms at speed 100) shrinks with it. A cooldown does not.
- A spell asked for during a turn waits and goes before the next normal hit (`Session.waiting`, one place, dropped 0.5 s after it could have gone).
- What is not the hero's own action keeps its own clock: the Attack Drone, the Skeleton Archer, the Warrior's bounce after a hit.
- Animation timing is client presentation. The client can play one main animation and show the remaining actions through their effects. A skill with a gameplay windup has a server-managed cast time.
- Shields, emergency heals, and dashes are examples of abilities the player triggers manually. The server validates manual actions and their cooldowns too.

**Built:** Rifle's equipped revolver fires automatically with its own cooldown at 2.5 times the rifle shot interval, between two rifle shots and never together with one; it takes half a turn. See [Ranger Revolver](../items/README.md#revolver-rifle-hero-second-hand).

**Auto attack (built, `AutoFight` in `ServerAuto.h`):** the AUTO button beside the bag, or Z, to farm a spot. The hero attacks the nearest monster within the range set in the settings menu (a slider, 1 to 10 whole tiles, 8 at first, kept on the device; at zoom 85 one sees 7 tiles ahead and 12 in the corners), measured from the spot where it was switched on or where the player walked him since; he casts each ready spell and comes back to the spot when nothing is left. Moving by hand pauses it, a death or teleport makes the new place the spot, logging out ends it. It only sends the same `Attack` and `UseSkill` messages a player would. It goes on until the player switches it off. The button says AUTO or MANUAL: in manual the hero attacks only the monster he is sent at and then stops. Quest auto (under the minimap) is separate: neither switches the other, and auto attack waits while the quest one runs.

**Planned:** Apply the same rules to more offensive spells, with an independent cooldown for each spell. Use the [player combat guide](../../../game/player-casting/README.md) for the intended controls and animation.

## Data (built, `V14__hero_skills.sql`)

| Table | Holds |
|---|---|
| `skill_definition` | `id` (the protocol's `u8` skill number, never reused), unique `code`, `name`, owning `hero_class` |
| `skill_rank` | one row per `(skill_id, rank)`, ranks from 1: `cooldown_ms`, `damage_multiplier`, `cast_range_centitiles`, `effect_radius_centitiles` |
| `hero_skill` | the rank a hero has learned: one row per `(hero_id, skill_id)`, always an existing rank |

- A hero only holds skills of its own class. The database refuses anything else (trigger), and `SkillService.grant` (teach or change a rank) says why.
- Every hero starts with its class's skill at rank 1: a trigger gives it to new ones.
- The world reads a hero's skills when it enters (`HeroStore.skills`). A rank changed later is seen at the next entry.

| Skill | ID | Class | Rank | Cooldown | Damage multiplier | Cast range | Radius |
|---|---|---|---|---|---|---|---|
| Bloody Grenade (`rifle_grenade`) | 0 | Rifle | 1 | 10 s | 3.00 | 648 | 245 |
| | | | 2 | 9 s | 3.50 | 648 | 245 |
| Weapon Bounce (`warrior_weapon_bounce`) | 4 | Warrior | 1 to 5 | passive | 1.00 | - | 347 (one jump) |

ID 3 was the Warrior's Splash, dropped in `V35`; the number is not used again.

The numbers are first guesses. The balance workbench lists skills as text only, so no reference game informed them.

## Active and passive (built, `V36__passive_skills.sql`)

`skill_definition.kind`: **ACTIVE** skills are pressed and have a cooldown (grenade, nova, ripple). **PASSIVE** skills work by themselves, have no button, and the server refuses a `UseSkill` for them.

## Weapon Bounce (passive, built)

Every normal hit of the Warrior that lands sends the weapon he holds on to the nearest monster within 3 tiles that it has not hit yet. A miss does not bounce. **Bounces = rank** (`skill_rank.bounces`), each at 40 % of a normal hit (`bounce_percent`), never of the bounce before. A monster is hit once a throw. It can wake monsters he did not attack. Inspired by Diablo Immortal's Spinning Shield and Chakram; the numbers are first guesses.

- Server: `World.hurl` and `World.hop`, 280 ms a leg, shorter when many bounces must fit before the next swing. Client: one `SkillCast` for each leg; `HeroGear::ThrowWeapon` flies a copy of the worn weapon, which is gone after its last hit; the weapon itself never leaves his hand.
- A skill's rank is raised in the skill menu (see "Skill trees").

## Skill animations (built)

`AN_Spell_<Grenade, Nova, Ripple>` in `/Game/Characters/HeroSimple`, made by `game/unreal_export/build_spell_anims.py`, played by `HeroGear::SpellClip`. The Warrior's normal hit has two sword cuts in turn, `AN_Spell_Slash` and `AN_Spell_Backslash` (`build_warrior_slash_anims.py`, `HeroGear::Slash`); he takes no aiming stance and draws no shots, and the copy of his weapon flies off when the cut strikes (0.18 s). They use the whole body, so they only play while the hero stands.

## What a skill may cost the server

A skill can do anything as long as its cost has a fixed limit: a set number of hits, one search through the monsters for each, and no work every tick. What grows is the messages: every hit is told to every player near it, so hits times viewers is the number to watch in crowds. Measure there before optimising.

## Range model

Movement and positions stay on whole tiles. A skill range is an integer in **hundredths of a tile** (`150` = 1.50 tiles). A target is in range when

    10_000 * (dx*dx + dy*dy) <= range * range

all in integers (use `long`). `150` includes the diagonal neighbours and excludes a tile two straight ahead.

- **Cast range** is checked from the caster to the target.
- **Effect radius** is checked from the impact tile to each affected actor.
- To keep the footprint of today's whole-tile rule `dx² + dy² <= r(r+1)`, use `100 * sqrt(r(r+1))` rounded **up** (range 1: 142, 2: 245, 4: 448, 6: 649; rounding down loses edge tiles at ranges 1 and 4).

## In combat today (not yet on this model)

The grenade (`UseSkill` 0, `World.useSkill`) still does a flat 5000 damage and uses the hero's attack range; its cooldown and radius come from its rank.

## Planned

- The grenade reads its damage multiplier and cast range from its rank.
- One range rule for server hits, client previews and auto-approach; the client gets the ranges from the server.
- Basic attacks may move to the same model later, keeping their present reach.

## Skill trees

Every class has three branches of eight places (`skill_branch`, `skill_definition.branch/spot`, migration V40), laid out as in
`game/inspiring images/skill menu example.jpeg`. That picture only shows the Medic's first branch; the other names and all numbers
are our first proposal.

- **Points**: one a level from level 2 (level - 1). The class's own skill is rank 1 for free. Points are never stored: they are
  worked out from the level and the learned ranks.
- **Opening a place**: one of its parents (`parent_a`, `parent_b`) is learned, and `branch_points` points are spent in the branch
  (4, 8 or 12 for the lower places).
- **Reset**: 500 gold, gives every point back.
- **Effects**: a passive has one `effect` and an `effect_value` a rank. `World.readSkills` adds them up per hero, `World.bonus` reads
  them: DAMAGE, ARMOR, HEALTH, SPEED, HIT, SKILL, COOLDOWN, RADIUS, KILL_HEAL, CRIT, GOLD, GUARD, HEAL, SUMMON. A new effect needs a
  line there; new numbers need only a migration. The pressed skills gain 10 % damage a rank.
- **Reference**: Path of Exile's small passives in the workbench (typically 10 % damage, 5 % life, 10 % armour a node); five ranks
  give about that.
- **Traffic**: `SkillRequest` (ask, spend, reset) and `HeroSkills` (18 bytes, 4 bits a place), only when something changes. Names and
  texts come once over HTTP, `GET /game/api/skills`.
- **Code**: server `SkillTree.java`, client `SkillMenu.cpp` (C or the round button above the bag). Pictures: `build_skill_menu_art.py`, then
  `import_skill_menu.py`. `Atlantis.SkillMenuShot 3 0 5 <file.png>` saves a picture of the menu without Play.
