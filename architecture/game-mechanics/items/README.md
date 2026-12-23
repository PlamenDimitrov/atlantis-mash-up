# Items

Items are rows in the database (`item`, with the stable id `class*100 + slot*10 + grade`) and skeletal meshes in Unreal (`/Game/Items/<Hero>/SKM_<Hero>_<Slot>_G<grade>`). The item `code` (`rifle_armor_g1`) names both.

- **Grade 0** is the basic leather clothes every hero wears under its gear: listed in the admin Items tab, never in a hero's equipment. The server refuses to equip it (`ItemService.equip`). The game must use the same service, not its own check.
- **Grade 1** is the **Water set** for every hero (names `Water Helm`, `Water Staff` and so on, `V38`; called Ranger, Apprentice, Squire and Healer before): the first armour set (and each class's weapon). Helm only for the rifle, mage and medic.
- **Planned: the Deep Water set**, the gear of Port Mercy (levels 500 to 600), for every hero: `Deep Water Helm`, `Deep Water Staff` and so on. Name only; its grade, numbers and look are not decided yet.
- **Sizes** (cells wide × high in the inventory grid, columns `width` and `height`): helm, armor, gloves, pants, boots 2×2; weapons 1×3; shields 2×2; the rifle hero's pistol 1×2 (not decided, change it in the database); potions 1×1.
- **Second hand** (slot `OFFHAND`): a shield for the mage and warrior. The medic carries no shield, only drones ([Attack Drone](#attack-drone-medic-second-hand)). Rifle uses the [Water Revolver](#revolver-rifle-hero-second-hand) in this slot.
- **Potions** (slot `POTION`, no class, ids from 981): used, not worn, and they stack (`hero_item.quantity`). Health and mana potions so far; they have no pictures or effect yet.
- **Planned:** items need agility, see [hero stats](../hero-stats/README.md).
- An item fits only its own hero class (potions: any). Equipping puts an item on and takes off what was in its slot.
- A hero carries items in `hero_item` (hero, item, equipped). Heroes also have `hp`, `max_hp`, `mana`, `max_mana` (300 each for now). Neither is in the game messages yet: the game client still dresses the hero from its own debug setting (Environment tab, Gear row).
- Each item has a picture: 1024 px PNG and a 128 px thumbnail, stored in the database and editable on the admin page (upload replaces both; the server makes the thumbnail).

Pictures are rendered from Unreal: `game/unreal_export/render_item_images.py` (in the open editor), `cut_item_images.py` (transparent background), `upload_item_images.py` (backend running).

Admin API: `/admin/api/items` (list, `PUT /{id}` name and description, `GET /{id}/thumb`, `GET` and `PUT /{id}/image`), `/admin/api/characters/{id}/items` (carried, give, take, `PUT /{itemId}/equipped`), `PUT /characters/{id}/stats`.

## Inventory grid (decided December 2026)

- Every hero has a backpack grid of **16 cells wide and 40 high**. An item lies on the cells from its top left cell `x`, `y` (columns `hero_item.x`, `y`) over its own `width` x `height`. The server refuses anything outside the grid or on cells of another item (409), and giving an item when no free spot of that size exists (409).
- `give` puts a new item on the first free spot (rows from the top, left to right). Moving is `PUT /admin/api/characters/{id}/items/{itemId}/position {x, y}`.
- A **worn** item lies in no cell (as in MU). Taking it off puts it on the first free spot, and fails when the grid has no room. Equipping something into an occupied slot sends the old piece back into the grid.
- Potions stack in one cell block (`quantity`).
- Game client: the Hud (`PlayerHud.cpp`) shows a portrait with health and mana bars and an Inventory button. The window draws the grid from `InventoryItem` messages (answer to `InventoryRequest`, one message per item, re-asked once a second until all arrived) and reads names, sizes and pictures from the public `GET /game/api/items` and `/game/api/items/{id}/thumb`. Health and mana come in `Vitals`, sent at enter and whenever the admin changes them. The client only shows; moving or wearing items in the game is not built.

## Item instances (decided December 2026)

- `item` is the **type** (name, picture, size, slot, grade). What a hero owns is an **instance**: one row in `item_instance` with its **own unique id** (`id`, a database identity number, unique in the whole game), the type (`item_id`), the owner (`hero_id`), where it is (`x`, `y` top left cell in the 16 x 40 grid, or `equipped` and then no cell) and `quantity` (potions stack in one instance). A hero may own many instances of one type.
- The admin API and the game protocol talk about instances: move, equip and remove take the instance id. `InventoryItem` carries `instanceId`.
- **Grade 0 is never an instance.** Every hero always wears the basic leather clothes: they cannot be given, put on or taken off, and they are shown nowhere (not in the grid, not on the hero panel, not in the game window). An empty place on the hero panel means "wearing the basic clothes". The Items tab still lists them as catalogue entries.
- **Hero panel** (admin edit pop-up and the game's Inventory window): seven places, Helm; Weapon 1, Armor, Weapon 2; Gloves, Pants, Boots. Weapon 1 is slot `WEAPON`, Weapon 2 is slot `OFFHAND` (shield, or the rifle hero's pistol).

## Moving and wearing in the game (decided December 2026)

- The client asks with `MoveItem` and `EquipItem` (instance id); the server runs the same `ItemService` as the admin page and answers with the inventory as it is afterwards. A refused change just returns it unchanged.
- Worn gear is a `u32` in `Vitals` and `Actor`: the grade in each place, 4 bits each (helm, armor, gloves, pants, boots, weapon, second hand). Every hero, bots too, is drawn from it; the debug Gear setting is gone.
- `item.dmg` and `item.armor` (`V13`) add to the hero's own numbers while worn. First guesses: weapon +15 dmg, pistol +5; armor 10, pants 8, shield 8, helm 6, gloves 4, boots 4. The top left corner shows average damage and armor.

## Revolver (rifle hero, second hand)

Item 171, "Water Revolver" (`V15`). Worn on the belt in a holster. While the hero attacks and it is equipped, the server adds one shot of **twice** the hero's damage roll every **2.5** rifle intervals (`Damage` flag 8); the client draws the revolver for that shot and puts it back. Its `+5 dmg` also adds to the rifle's shots, as any worn item. Meshes: `build_revolver.py` (static: `SM_Rifle_Revolver`, `SM_Rifle_Holster`).

## Attack Drone (medic, second hand)

Item 471, "Water Drone" (`V34`; "Attack Drone" before `V38` and in the code), grade 1. She holds its stick in her left fist and the drone circles her. The server shoots it every **2.2 s** for **35 %** of her damage roll, up to **7** tiles, at her target or else at a monster that is after her or her archer; it never starts a fight (`Damage` flag 128). With the drone worn her own hit is **60 %**.

The drone also calls a **Skeleton Archer** (mob type 15, ids from `0xC0000000`): **60 %** of her health, armor 10, one arrow every **2.8 s** for **90 %** of her roll, range **6**. It follows her, monsters go for it, and it comes back **30 s** after it dies.

## Medic's beam (weapon)

With a weapon worn her attack is a beam that fades over a second, range **6** (the rifle's). It jumps once, up to **3** tiles from the monster, to the most hurt friend there (her archer, another hero or theirs; not herself) and heals **40 %** of the damage. There are no teams yet, so every hero is a friend. All numbers are first guesses, not taken from a reference game.

Meshes: `build_drone_stick.py` (`SM_Medic_DroneStick`), `build_medic_drone_hq.py` (`SM_MedicDrone_HQ`), `build_mobs.py -- skeleton_archer`.

## Shields and the warrior's helm (`V19`)

Mage and warrior wear their second-hand item as a static mesh on the left forearm (`build_shields.py` makes `SM_<Hero>_Shield` and the item picture; `HeroGear.cpp` places it). Item 311 "Water Helm" completes the warrior's set; its model is made in `build_gear.py`.

## The Warrior's second hand (`V39`)

He may wear a **second sword** or a **shield** in the Weapon 2 place. The second sword is the same item, marked `item_instance.second_hand`.

- **Two swords:** both give their full damage, a rare one its x1.5, and the second counts as a piece of the set. **Shield:** armor instead.
- **Rare option of a shield (Mage too): 3 % more of all armor**, on top of its x1.5. Rare swords have no option of their own yet.
- Equip puts a sword in the free hand, or changes the first one when both are full; dragging it on Weapon 2 asks for the second hand. Without a first sword the second moves over. Equip best keeps a shield he wears, else takes his two best swords.
- Protocol: `equipped` and `EquipItem.on` 2 is the second hand; bit 28 of `gear` says the second hand holds a sword. The client draws the same model mirrored on the left hand (`UHeroGear::SecondSword`). His attack still swings the right arm only.
- The idea and the numbers are the user's own; the workbench has no comparable two-weapon numbers.

## Rare items (decided 2026-12-20, `V30`)

- A **rare** item is an ordinary **grade 1** instance with `item_instance.rare` set: same type, model and size, **half as much again damage and armor (x1.5; it was x2 until 2026-12-20, because a x2 blue made every white piece of its grade useless)**. Grade 0 is never rare. Blue name and background in the inventory and the vault.
- **Drop:** only elites (20 %) and bosses (50 %), first numbers to be tuned later. Normal monsters drop a **plain** grade 1 piece 3 % of the time. A random grade 1 piece of the killer's class, straight into the grid (`ItemDrop` shows it); with no room it is lost.
- **Look:** an overlay material, `/Game/Items/M_RareGlow` (`build_rare_glow.py`): water ripples, light that moves over the piece and never covers the paint (chosen by the user 2026-12-22, after MU's sliding shine). It is the default of every grade; a grade gets its own glow by an entry `M_RareGlow_G<grade>` in that script, which `UHeroGear::Glow` takes when it exists. In the bag and on the hero panel a rare item has a blue frame and a breathing blue light round its picture. One more draw per rare piece, not drawn beyond 40 m. `Vitals` and `Actor` carry `rare`, one bit a worn place.
- **Recycling:** at a city keeper, any grade 1 piece of the backpack: **50 gold** plain, **one upgrade stone** rare (`SellItem`; safe zone only, not worn or stored). A drop with no room in the backpack is recycled at once, so AFK farming never fills it. Stones and +N levels: [gear upgrades](../upgrade-gear/README.md).
- The numbers are the user's own; the balance workbench has no usable rare-item data.

## Quest lines (`V31`)

Table `quest` (one line a class, done in order) and `hero_quest` (step, taken, progress). Given and handed in at the vault keeper of the city the quest is in (keeper id = map id; new classes start there). Kinds: `KILL` a monster type, `SKILL` use the class skill, `VISIT` reach a tile. Warrior "Shield of the City" and Medic "Field Medic", six each; both use the one elite and end with Cetus, whose reward includes a rare weapon. The texts travel with the login answer; `Quest` gives step and progress. Rifle and mage (`V42`): six each in Water City, with Old Ironjaw as elite and the Kraken as boss, same rewards. Edit the table and restart the backend to change quests.

## Auto mode (2026-12-20)

Under the minimap: the quest label, then **Info** (a window with how to do the quest: monster, place, recommended level, reward) and **Auto**. Auto runs in the client (`ServerAuto.cpp`) with the map's own route finder: go to the keeper of the quest's city, take the quest, walk to the hunting ground (`TargetX/Y` from the quest and its monster's camp), fight the quest's monster kind, go back, hand in, take the next. Below the quest's recommended level (`quest.min_level`) it farms the best camp the hero's level allows first. It stops on its own when the hero moves by hand, dies 3 times, cannot reach a place, leaves Land City or the line is done. The server only notes auto on and off (`QuestRequest` action 2 and 3) for the [event log](../../events-log/README.md); it trusts nothing from it.

## Sets and why white items matter (decided 2026-12-20)

Why: with a x2 rare, a blue piece of a grade beat every white piece of that grade for good. Games that avoid this (Diablo 2, MU Online, Path of Exile, Diablo Immortal) make rarity a small bonus and make the **tier or level** the big step, so a better tier beats a better rarity of the old one, and plain items are crafting or recycling material. The numbers are ours, not taken from them (the workbench has no usable item data for them).

- **Set bonus** (`HeroStore.SELECT`): the pieces worn of one grade are a set. One piece gives nothing; a **pair gives +30 %** of the damage and armor of those pieces, 3 pieces +35 %, 4 +40 %, 5 +45 %, 6 +50 %, all 7 +60 %. A rare piece counts as a piece and adds its x1.5 as well. So two whites (+30 % of both) beat a lone blue (+50 % of one piece) once a hero has more than one worn piece, and a full white set is far ahead of anything partial.
- **Planned, not built:** each new grade about x2.5 to x3 the base stats of the one before, with a level requirement, so a white of the next grade beats a blue of the last. Grade 2 and above do not exist yet.
- The Item window says the set rule on every piece of grade 1 and up.
