# Player combat and casting

The player chooses the target, moves, and decides when to use defensive abilities. Basic attacks and designated offensive abilities fire automatically as they become ready against the active target. A ready ability waits for a valid target in range. The hero stops attacking when the player stops the attack or the target dies.

## Rifle (built)

The equipped Ranger Revolver stays holstered at the belt between shots. It fires an extra shot at the current target every 2.5 rifle shot intervals while attacking. The client shows Rifle drawing it, firing, and returning it to the holster.

For animation polish, give the revolver draw-and-fire animation priority when both weapons fire together. Use a muzzle flash or tracer to show the rifle shot during the same moment.

## Mage and manual abilities (planned)

Mage's designated instant offensive spells each have their own cooldown. If two are ready against the same target, both can resolve together. Show one cast gesture and both spell effects. Define a server-side cast time for any spell whose windup affects gameplay.

The player triggers shields, emergency heals, and dashes manually so they can react when the timing matters.

See the [server combat rules](../../architecture/game-mechanics/skills/README.md#automatic-offense-and-manual-abilities) and [Ranger Revolver item details](../../architecture/game-mechanics/items/README.md#revolver-rifle-hero-second-hand).
