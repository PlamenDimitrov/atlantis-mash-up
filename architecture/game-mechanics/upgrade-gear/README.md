# Upgrade gear

**Status: decided as an idea (2026-12-21), not built.** Every task below is open: `[ ]` means not done. An agent may pick the next open task in order. Tick it `[x]` with the date when it works in a running build, and keep "What is built" true.

Read `../../items/README.md` first: grades, rare items, sets and recycling are described there.

## The idea

A worn piece of gear can be upgraded from **+0** up to a cap that depends on its grade. Each level adds a share of the item's own base damage or armor.

- **Material:** the upgrade is paid with **Upgrade Stones**, which come only from **salvaging rare items**.
- **Transfer:** the + level moves for free to a new piece of the same class and slot, so an upgrade is never wasted when the player changes gear.

This is a hybrid of two references:

| | Diablo Immortal (what we take) | MU Immortal (what we take) |
|---|---|---|
| Can an upgrade fail? | **No.** Every attempt succeeds | — |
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
| **Weapon Upgrade Stone** | weapon, Ranger Revolver | weapon, Ranger Revolver |
| **Armor Upgrade Stone** | helm, armor, gloves, pants, boots, shield | helm, armor, gloves, pants, boots, shield |

- **A stone has no class.** Any hero can use any Weapon Upgrade Stone, so stones can be traded freely between players.
- **Stones stack**, like potions: one inventory cell (1 × 1) with a quantity.
- **The only source is salvaging rares.** Monsters and city keepers never give stones, so the supply follows elite and boss kills (rares drop from elites 20 % and bosses 50 %).
- **Salvage**, at a city keeper, in a safe zone only, never a worn or stored piece:
  - a grade 1 rare gives **1 stone** of its kind;
  - higher grades give more (to be decided when grade 2 exists).
- **Salvage replaces the 500 gold** a rare gives at recycling today. Plain pieces still recycle for 50 gold.
- **Selling to a city keeper** gives gold: a fixed floor price, first guess **200 gold** per stone. Keepers **never sell** stones.
- **Trading:** players buy and sell stones from each other for gold once trading exists (roadmap: economy milestone). A stone is not bound to a hero.

## Upgrading

- **Each grade has a cap:** grade 1 up to **+9**, grade 2 up to +12, grade 3 up to +15. The cap is what makes a new grade worth having.
- **Every attempt succeeds.** No failure, no drop in level, no item ever breaks.
- **Bonus:** each level adds **+5 % of the item's own base** damage (weapons) or armor (armor pieces). So +9 is +45 %.
  - The bonus counts on top of the rare ×1.5 and before the set bonus. Check the order in `HeroStore.SELECT` when building.
- **Cost per level (first guess):** the stones go up about ×1.4 per level, plus a small gold fee of `100 × new level`.

| To reach | +1 | +2 | +3 | +4 | +5 | +6 | +7 | +8 | +9 |
|---|---|---|---|---|---|---|---|---|---|
| Stones | 1 | 1 | 2 | 3 | 4 | 6 | 8 | 11 | 15 |
| Gold | 100 | 200 | 300 | 400 | 500 | 600 | 700 | 800 | 900 |

Total to +9: **51 stones**, 4,500 gold. Tune this against real drop rates.

## Transfer

- The + level moves from one piece to another of the **same hero class and same slot**, for example Rifle Armor to Rifle Armor.
- **Free:** no stones and no gold.
- The source piece goes back to +0.
- **The cap still counts.** If the source is above the target's cap, the target gets its cap and the **rest stays on the source**. For example, a +12 grade 2 piece moved to a grade 1 piece: the target becomes +9, the source keeps +3.
- **Offered automatically** when the player equips a lower-level piece over a higher one in the same slot. Also available by hand at a city keeper.

## How it looks

- **Name:** "Rifle Armor +7". **"+N" is the assumed style.** The user has not chosen between "+N" and "Rank N"; ask before building the screens.
- **Icon:** a small "+7" in the corner of the inventory cell.
- **Tooltip:** "+7 / 9" (level / cap of the grade), and the bonus, for example "+35 % armor".
- **Glow on the model** at +5 and +9 (and later +12, +15), so other players see it.
  - `Actor` already carries the grade, 4 bits per place. Send only the glow step, 2 bits per place, not the full level, to keep traffic low.

## Rules

1. **The server decides everything:** cost, result, transfer, salvage. The client only asks and shows.
2. **Every upgrade, transfer and salvage is one database transaction.** Stones and gold are taken and the level is written together, or nothing happens.
3. **Every upgrade, transfer and salvage goes into the event log** (`../../events/`).
4. **The + level counts toward Power** (`../../player-power-rating/`).

## Tasks

### Phase 1: stones and salvage

- [ ] **Stone item types:**
  - two rows in `item` (no class, stacking, 1 × 1), with ids outside the class ranges;
  - pictures, like the other items.
- [ ] **Salvage a rare:**
  - change recycling at the keeper so a rare gives its stone instead of 500 gold;
  - a weapon or revolver gives a Weapon Upgrade Stone, any other piece an Armor Upgrade Stone;
  - same safe-zone and not-worn rules as `SellItem`. Decide whether to reuse `SellItem` or add a `Salvage` message.
- [ ] **Sell stones to a keeper** for the floor price (200 gold each, all of a stack or a chosen count).
- [ ] **Auto farming option:** "salvage spare rares" (off by default). See `../../features/AUTO_FARMING.MD`: rares are kept by default today.

### Phase 2: upgrade

- [ ] **Store the level:** a `plus` column on `item_instance` (next free Flyway migration), 0 by default.
- [ ] **Bonus in the stats:** `+5 %` of the item's base per level, in `HeroStore.SELECT` (or wherever worn stats are summed).
- [ ] **Upgrade message:** `UpgradeItem(instanceId)` in `server/protocol/messages.json`. The server checks cap, stones and gold, applies the change in one transaction and answers with the inventory. Regenerate `Protocol.java` and `GameProtocol.h`, never by hand.
- [ ] **Upgrade screen:** in the Item window, the current level, the next level's bonus, the cost, and an Upgrade button.
- [ ] **Show the level:** "+N" in the name, on the icon and in the tooltip.

### Phase 3: transfer

- [ ] **Transfer message:** `TransferUpgrade(fromInstanceId, toInstanceId)`, with the same class, same slot and cap rule. Any level above the target's cap stays on the source.
- [ ] **Offer on equip:** when a lower-level piece replaces a higher one in the same slot, ask "Move +N to the new piece?".
- [ ] **Transfer at a keeper:** pick two pieces by hand.

### Phase 4: looks and links

- [ ] **Glow steps** on the model at +5 and +9: 2 bits per worn place in `Actor` and `Vitals`.
- [ ] **Power:** add the + level to the Power formula, once Power exists.
- [ ] **Trading:** stones listed and bought between players, as part of the economy milestone.

## Open questions (for the user)

- "+N" or "Rank N" in the game?
- Is +5 % per level the right size, compared with rare ×1.5 and the set bonus?
- Should salvaging an elite or boss rare give more than 1 stone?
- The keeper's floor price for a stone (200 gold is a first guess).

## What is built

Nothing yet. Rares are still recycled for 500 gold (`../../items/README.md`, "Rare items").
