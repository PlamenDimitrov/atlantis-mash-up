# Upgrade gear

**Status: server and admin page built and tested on 2026-12-23 (`V46`, protocol 20). The game screens are built and checked in a test picture, not in Play yet.** Tasks: `[x]` works, `[ ]` open. Keep "What is built" true.

Read `../../items/README.md` first: grades, rare items, sets and recycling are described there.

## The idea

A worn piece of gear can be upgraded from **+0** up to a cap that depends on its grade. Each level adds a share of the item's own base damage or armor.

- **Material:** the upgrade is paid with **Upgrade Stones**, which come from **salvaging rare items** and, up to 30 a day, from **monsters**.
- **Transfer:** the + level moves for free to a new piece of the same class and slot, so an upgrade is never wasted when the player changes gear.

This is a hybrid of two references:

| | Diablo Immortal (what we take) | MU Immortal (what we take) |
|---|---|---|
| Can an upgrade fail? | — | **Yes**, with safe levels and a guarantee after enough failures (our own rule) |
| Transfer | **Free**, same slot, respects the cap | — |
| What limits progress | **Materials from salvaging gear** | — |
| How it looks | — | **"+N"** on the item, look changes at some levels |
| Materials | — | **Separate materials** for different upgrades (Jewel of Bless, Jewel of Soul), from drops and capped shops, never unlimited for gold |

Sources:

- MU Immortal client config: `cfg_item_equip_intensify.lua`, `cfg_item_equip_zhuanyi.lua`, `cfg_item_buy.lua` in `arpg-design-workbench/real game code/MU Immortal client lua/config/data/`.
- Diablo Immortal: [Den of Geek: Rank Transfer](https://www.denofgeek.com/games/diablo-immortal-rank-transfer-explained), [Diablo Wiki: Item Upgrade](https://diablo.fandom.com/wiki/Item_Upgrade_(Diablo_Immortal)).

## Materials: Upgrade Stones

There are two stones:

| Stone | Comes from salvaging a rare… | Upgrades… |
|---|---|---|
| **Weapon Upgrade Stone** | weapon, Water Revolver, Attack Drone | weapon, Water Revolver, Attack Drone |
| **Armor Upgrade Stone** | helm, armor, gloves, pants, boots, shield | helm, armor, gloves, pants, boots, shield |

- **A stone has no class.** Any hero can use any Weapon Upgrade Stone, so stones can be traded freely between players.
- **Stones stack**, like potions: one inventory cell (1 × 1) with a quantity.
- **Two sources** (user, 2026-12-23): salvaging rares, and monsters. City keepers never give stones.
- **Monster drops:** a normal monster 1 in 200 kills, an elite 1 in 5, a boss always one (first guesses); weapon or armor at random. **At most 30 a day per hero**, counted from midnight UTC; salvaged rares do not count. "Reset daily drops" in the hero window of the admin page gives a hero the full 30 again. Nothing drops when the bag has no room for it.
- **Salvage**, at a city keeper, in a safe zone only, never a worn or stored piece:
  - a rare gives **1 stone** of its kind (500 gold when there is no room for the stone);
  - an upgraded piece cannot be recycled: move its level first;
  - a rare drop that finds the bag full becomes a stone by itself, or 500 gold when that does not fit either.
- **Salvage replaces the 500 gold** a rare gives at recycling today. Plain pieces still recycle for 50 gold.
- **Selling to a city keeper** gives **200 gold** per stone (first guess), one stone a tap. Keepers **never sell** stones.
- **Trading:** players buy and sell stones from each other for gold once trading exists (roadmap: economy milestone). A stone is not bound to a hero.

## Upgrading

- **Each grade has a cap:** **15 levels per grade** (user, 2026-12-23): grade 1 up to **+15**, grade 2 up to +30, and so on. The cap is what makes a new grade worth having.
- **An attempt can fail**, see "Chance and safe levels". An item never breaks.
- **Bonus:** each level adds **+5 % of the item's own base** damage (weapons) or armor (armor pieces). So +15 is +75 %: a white +10 equals a rare +0.
  - It is added to the rare bonus (white 100 % + 5 % a level, rare 150 % + 5 % a level), before the set bonus. The drone has no damage of its own: its shots grow 5 % a level.
- **Cost per attempt**, paid also when it fails: stones as below and `100 × new level` gold. All numbers are in the table `upgrade_step` (levels 1 to 30); change them there, no code needed.

| To reach | +1 | +2 | +3 | +4 | +5 | +6 | +7 | +8 | +9 | +10 | +11 | +12 | +13 | +14 | +15 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Stones | 1 | 1 | 2 | 2 | 3 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |

### Chance and safe levels

- **Every third level is safe:** +3, +6, +9, +12, +15 and so on. Between two safe levels lies a **range** of three upgrades.
- **A failure drops the item to the last safe level**, never below it. So a range needs three successes in a row.
- **The chance gets lower with each range and is capped:** nothing (event, item, premium) lifts it above the cap of its range. Three in a row stays rare; only a few lucky players pass a range on the first try.
- **Guarantee:** each range has its own number of failures, X. After X failures in a range the next upgrades all succeed until the next safe level. The count starts at 0 in every range.
- The screen shows the chance and the failures left until the guarantee.

First guess, to tune against real drop rates (averages calculated with the costs above, guarantee included):

| Range | Chance per upgrade (cap) | Safe level at the first try | X failures until the guarantee | Tries on average | Stones on average | Stones at worst (about) |
|---|---|---|---|---|---|---|
| +0 to +3 | 60 % | 21.5 % | 3 | 6 | 7 | 16 |
| +3 to +6 | 45 % | 9.1 % | 6 | 10 | 23 | 50 |
| +6 to +9 | 30 % | 2.8 % | 10 | 15 | 65 | 120 |
| +9 to +12 | 22 % | 1.0 % | 14 | 19 | 141 | 229 |
| +12 to +15 | 15 % | 0.3 % | 18 | 23 | 240 | 338 |

One piece to +9 takes about **95 stones** on average, to +15 about **475**. Grade 2 goes on from 14 % and 20 failures down to 10 % and 30.

## Transfer

- The + level moves from one piece to another of the **same hero class and same slot**, for example Rifle Armor to Rifle Armor.
- **Free:** no stones and no gold.
- The source piece goes back to +0.
- The count of failures moves with the level. A lower level the target had goes back to the source.
- **The cap still counts.** If the source is above the target's cap, the target gets its cap and the **rest stays on the source**. For example, a +20 grade 2 piece moved to a grade 1 piece: the target becomes +15, the source keeps +5.
- **Offered automatically** when the player equips a lower-level piece over a higher one in the same slot. Also by hand in the upgrade window ("Move +N here"), anywhere.

## How it looks

- **Name:** "Rifle Armor +7". "+N" is the style.
- **Icon:** a small "+7" in the corner of the inventory cell.
- **Tooltip:** the damage or armor with the bonus in it.
- **Glow on the model** at +5 and +9 (and later +12, +15), so other players see it.
  - `Actor` already carries the grade, 4 bits per place. Send only the glow step, 2 bits per place, not the full level, to keep traffic low.

## Rules

1. **The server decides everything:** cost, the roll and its result, transfer, salvage. The client only asks and shows.
2. **Every upgrade, transfer and salvage is one database transaction.** Stones and gold are taken and the level is written together, or nothing happens.
3. **Every upgrade, transfer and salvage goes into the event log** (`../../events/`).
4. **The + level counts toward Power** (`../../player-power-rating/`).

## Tasks

### Done on the server (2026-12-23), screens still to be seen in Play

- [x] Stones (items 991 and 992, slot `UPGRADE`, shown as the category "Upgrades" on the admin page), their pictures, salvage and selling.
- [x] Level, failures, chance, guarantee, cap and bonus.
- [x] Transfer, by hand and offered on equip.
- [ ] Upgrade window, "+N" on icons and names, keeper texts: built, **test in Play**.

### Open

- [ ] **Auto farming option:** "salvage spare rares" (off by default). See `../../features/AUTO_FARMING.MD`.
- [ ] **Glow steps** on the model at some levels: 2 bits per worn place in `Actor` and `Vitals`.
- [ ] **Power:** add the + level to the Power formula, once Power exists.
- [ ] **Trading:** stones listed and bought between players, as part of the economy milestone.

## Open questions (for the user)

- "Each range requires a minimum of X attempts" is built as the guarantee: X failures, then it succeeds. A lucky first try stays possible.
- The chances, X, costs, +5 % a level and 200 gold are first guesses.
- Should an elite or boss rare give more than 1 stone?

## What is built

- **Rules:** `ItemService.java`: `upgrade`, `transferUpgrade`, `recycle`, `stoneFor`, `giveStone` (daily cap `STONES_A_DAY`); the drop chances are `STONE_PER_MILLE` in `World.java`. Each is one transaction under the hero's inventory lock.
- **Data:** `V46__upgrade_gear.sql`: the stones, `item_instance.plus` and `plus_fails`, and `upgrade_step`.
- **Messages:** `UpgradeItem` (carries the level and failures the player saw, so a repeated packet does nothing), `TransferUpgrade`, `UpgradeResult`. The costs come from `GET /game/api/upgrades`.
- **Event log:** `UPGRADE`, `UPGRADE_FAIL`, `UPGRADE_MOVE`; salvage is logged as `RECYCLE`.
- **Client:** `FPlayerHud::BuildUpgradeWindow`. **Pictures:** the user's, cut out by `cut_upgrade_stones.py` (weapon = red sword, armor = green shield).
- **On the ground:** `HeroFx::DropStone` and `StoneArt.h`: it jumps out of the monster, lies 2.2 s in a beam with its name, then flies to the hero. Console in Play: `Atlantis.BagShot drop` shows both.
- **Testing:** give stones with a count on the admin page.
