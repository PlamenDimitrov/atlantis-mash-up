# Items

Items are rows in the database (`item`, with the stable id `class*100 + slot*10 + grade`) and skeletal meshes in Unreal (`/Game/Items/<Hero>/SKM_<Hero>_<Slot>_G<grade>`). The item `code` (`rifle_armor_g1`) names both.

- **Grade 0** is the basic leather clothes every hero wears under its gear: listed in the admin Items tab, never in a hero's equipment. The server refuses to equip it (`ItemService.equip`). The game must use the same service, not its own check.
- **Grade 1** is the first armour set (and each class's weapon). Helm only for the rifle, mage and medic.
- **Sizes** (cells wide × high in the inventory grid, columns `width` and `height`): helm, armor, gloves, pants, boots 2×2; weapons 1×3; shields 2×2; the rifle hero's pistol 1×2 (not decided, change it in the database); potions 1×1.
- **Second hand** (slot `OFFHAND`): a shield for the mage, warrior and medic. Rifle uses the [Ranger Revolver](#revolver-rifle-hero-second-hand) in this slot.
- **Potions** (slot `POTION`, no class, ids from 981): used, not worn, and they stack (`hero_item.quantity`). Health and mana potions so far; they have no pictures or effect yet.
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

Item 171, "Ranger Revolver" (`V15`). Worn on the belt in a holster. While the hero attacks and it is equipped, the server adds one shot of **twice** the hero's damage roll every **2.5** rifle intervals (`Damage` flag 8); the client draws the revolver for that shot and puts it back. Its `+5 dmg` also adds to the rifle's shots, as any worn item. Meshes: `build_revolver.py` (static: `SM_Rifle_Revolver`, `SM_Rifle_Holster`).

## Shields and the warrior's helm (`V19`)

Mage, medic and warrior wear their second-hand item as a static mesh on the left forearm (`build_shields.py` makes `SM_<Hero>_Shield` and the item picture; `HeroGear.cpp` places it). Item 311 "Squire Helm" completes the warrior's set; its model is made in `build_gear.py`.

