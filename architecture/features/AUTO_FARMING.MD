# Auto Farming

**Status:** Planned. Auto Farming is a core play mode available free to every player. The player chooses a map and hunt mode, presses **Auto**, and can watch their hero move, fight, collect loot and recycle unwanted items without repeated input. Built-in automation covers the routine work players would otherwise automate with bots.

## Hunt modes

| Mode | Where | Behavior |
|---|---|---|
| **Farm mobs** | Floors 1 and 2 | Farm a selected mob spot for XP. Floor 1 has regular mobs only. |
| **Hunt goldens** | Floor 2 | Seek available goldens for coins and selected drops. Farm a fallback mob spot while waiting. |
| **Hunt boss** | Floor 2 | Head to the boss when it is alive and reachable. Farm a fallback mob spot between boss spawns. |

## Loot and recycling

Auto Farming collects eligible drops and gold. With recycling enabled, the server converts items that match the player's recycling rules into gold. Equipped gear, locked items, rare drops, and potential upgrades are kept by default. If the inventory is full and nothing qualifies for recycling, pause and tell the player why.

## Server and HUD

- The client sends the hunt settings when starting, stopping, or changing the hunt. The server owns target selection, movement, combat, pickup and recycling. Reuse the existing gameplay systems for each action.
- Reconsider the next action when the target dies or becomes unreachable, a relevant monster spawns, or inventory capacity changes. Use existing world events and scheduled actions. Avoid a separate polling loop per hero.
- Show the selected mode and current action on the HUD. For example, **Farming mobs · waiting for boss**. Keep **Stop** easy to reach.

## First playable version

Build Floor 1 mob farming, automatic pickup, and recycling first. Test a complete hands-off loop where the hero farms, collects drops, recycles eligible items for gold, and resumes farming. Add Floor 2 golden and boss priorities through the same hunt logic.
