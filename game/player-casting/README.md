# Player combat and casting

The player chooses the target, moves, and decides when to use defensive abilities. Basic attacks and designated offensive abilities fire automatically as they become ready against the active target. A ready ability waits for a valid target in range. The hero stops attacking when the player stops the attack or the target dies.

## Rifle (built)

The equipped Ranger Revolver stays holstered at the belt between shots. It fires an extra shot at the current target every 2.5 rifle shot intervals while attacking, between two rifle shots. The client shows Rifle drawing it, firing, and returning it to the holster.

The two weapons never fire together: a hero does one thing at a time.

## Mage and manual abilities (planned)

Mage's designated instant offensive spells each have their own cooldown. If two are ready, they go one after the other, each taking a turn as long as the attack speed says. Define a server-side cast time for any spell whose windup affects gameplay.

The player triggers shields, emergency heals, and dashes manually so they can react when the timing matters.

See the [server combat rules](../../architecture/game-mechanics/skills/README.md#automatic-offense-and-manual-abilities) and [Ranger Revolver item details](../../architecture/game-mechanics/items/README.md#revolver-rifle-hero-second-hand).
