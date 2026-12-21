# Skills

The server decides everything about a skill: who has it, whether it can be cast, what it hits.

## Automatic offense and manual abilities

- The player chooses a target by attacking it. Basic attacks and automatic abilities follow that target while it is valid. Each action checks its own cooldown and range on the server. An out-of-range action stays ready. Stopping the attack or losing the target ends automatic offense until the player attacks again.
- The server may resolve multiple instant actions on the same world tick. Recheck the target after each action so a follow-up cannot hit a target the previous action killed or start a fight with a new one.
- Animation timing is client presentation. The client can play one main animation and show the remaining actions through their effects. A skill with a gameplay windup has a server-managed cast time.
- Shields, emergency heals, and dashes are examples of abilities the player triggers manually. The server validates manual actions and their cooldowns too.

**Built:** Rifle's equipped revolver fires automatically with its own cooldown at 2.5 times the rifle shot interval. If both shots are ready on the same tick, the revolver goes first and the rifle fires if the target survives. See [Ranger Revolver](../items/README.md#revolver-rifle-hero-second-hand).

**Planned:** Apply the same rules to Mage's instant offensive spells, with an independent cooldown for each spell. Use the [player combat guide](../../../game/player-casting/README.md) for the intended controls and animation.

## Data (built, `V14__hero_skills.sql`)

| Table | Holds |
|---|---|
| `skill_definition` | `id` (the protocol's `u8` skill number, never reused), unique `code`, `name`, owning `hero_class` |
| `skill_rank` | one row per `(skill_id, rank)`, ranks from 1: `cooldown_ms`, `damage_multiplier`, `cast_range_centitiles`, `effect_radius_centitiles` |
| `hero_skill` | the rank a hero has learned: one row per `(hero_id, skill_id)`, always an existing rank |

- A hero only holds skills of its own class. The database refuses anything else (trigger), and `SkillService.grant` (teach or change a rank) says why.
- Every Rifle hero has the grenade at rank 1: a trigger gives it to new ones.
- The world reads a hero's skills when it enters (`HeroStore.skills`). A rank changed later is seen at the next entry.

| Skill | ID | Class | Rank | Cooldown | Damage multiplier | Cast range | Radius |
|---|---|---|---|---|---|---|---|
| Bloody Grenade (`rifle_grenade`) | 0 | Rifle | 1 | 10 s | 3.00 | 648 | 245 |
| | | | 2 | 9 s | 3.50 | 648 | 245 |

The numbers are first guesses. The balance workbench lists skills as text only, so no reference game informed them.

## Range model

Movement and positions stay on whole tiles. A skill range is an integer in **hundredths of a tile** (`150` = 1.50 tiles). A target is in range when

    10_000 * (dx*dx + dy*dy) <= range * range

all in integers (use `long`). `150` includes the diagonal neighbours and excludes a tile two straight ahead.

- **Cast range** is checked from the caster to the target.
- **Effect radius** is checked from the impact tile to each affected actor.
- To keep the footprint of today's whole-tile rule `dx² + dy² <= r(r+1)`, use `100 * sqrt(r(r+1))` rounded **up** (range 1: 142, 2: 245, 4: 448, 6: 649; rounding down loses edge tiles at ranges 1 and 4).

## In combat today (not yet on this model)

The grenade (`UseSkill` 0, `World.useSkill`) does **not** read its rank yet: it uses the hero's attack range, radius 2, a flat 5000 damage, no cooldown, and only checks the class.

## Planned

- The grenade reads its learned rank: cast only when learned, cooldown, damage multiplier, both ranges.
- One range rule for server hits, client previews and auto-approach; the client gets the ranges from the server.
- Basic attacks may move to the same model later, keeping their present reach.
