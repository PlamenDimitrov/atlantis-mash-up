# How the game UI is built

**Status:** built, in the C++ module `unreal/AtlantisMashUp/Source/AtlantisMashUp/`. There was no document for this before 2026-12-21.

## The rule

- The UI is **Slate in C++**, not UMG and not Blueprints. A screen is a class or a few `S...` widget classes inside one `.cpp`, with its state kept in a plain class (the "Hud").
- The client **only shows**. It never decides gameplay (strictly server authoritative): a button sends a protocol message and the screen shows what the server answers. Example: `EquipItem` and `EquipAll`, then the server sends `InventoryItem` messages again.
- The UI reads no per-frame gameplay logic from Tick; it updates when a message arrives (see `../../unreal-mcp/EVENT_DRIVEN.md`).

## Where each screen is

| Screen | Code | Notes |
|---|---|---|
| Hero HUD: portrait, health and mana, gold, damage, armor | `PlayerHud.cpp/.h` | attached to the viewport with `AddViewportWidgetContent` (root layer 6, inventory window layer 7) |
| Inventory window: hero panel (7 places), grid, item view, **De-equip all** and **Equip best gear** buttons | `PlayerHud.cpp` (`SEquipmentPanel`, `SInventoryGrid`, `FPlayerHud::Wear/UnequipAll/EquipBest`) | items come as `InventoryItem` messages; names, sizes and thumbnails from `GET /game/api/items` and `/items/{id}/thumb` |
| Stats window | `PlayerHud.cpp` (`BuildStatsWindow`) | |
| Mini map, big map, quest label with [Info] and [Auto] | `MiniMap.cpp`, `ServerAuto.cpp` | |
| Action pad, combat numbers | `ActionPad.cpp`, `CombatOverlay.cpp` | |
| City NPC dialogue, quest box, recycling | `CityDialogue.cpp` | |
| **Debug menu** (tabs Login, Enviro, Hero, Quality) | `ServerLink.cpp` (`BuildPanel`) | development only |

## How a screen talks to the server

1. The Hud has `TFunction` callbacks (`OnEquipItem`, `OnEquipAll`, `OnMoveItem`, ...). `ServerLink.cpp` sets them and each one builds a protocol message and calls `Send`.
2. Messages are defined once in `server/protocol/messages.json`; `python server/protocol/generate.py` writes `GameProtocol.h` and `Protocol.java`. Never edit those by hand. A new or changed message raises the protocol `version`, and the client and the backend must be rebuilt and restarted together.
3. When a message arrives, `ServerLink.cpp` calls the Hud (`AddItem`, `SetVitals`, ...) and the widgets read the new state.
4. A change that the server may refuse (no room in the grid, for example) must still leave the screen true: ask for the inventory again and show that.

## Rules for new UI

- **Debug additions go inside a Debug menu tab** (Quality, Hero, ...), never a separate button outside the menu. A feature for players goes in the HUD or its window.
- **Touch first:** the target is a phone. Buttons big enough for a thumb (the map's close button is 104 px), no hover, drag with a hold.
- Anything long (a dialog, a list) uses scroll boxes; the bag grid is 7 cells wide (no sideways scrolling on a phone) and 92 high; the server repacks items that lie outside the grid when it starts.
- Text and numbers that come from the game (names, damage) come from the server data, never typed into the client.

## How to add or change a screen

1. State and callbacks in the Hud header; widgets and layout in the `.cpp`.
2. If it needs the server: edit `messages.json`, run `generate.py`, add the server handler (`World.java`) and the service method, then wire the callback in `ServerLink.cpp`.
3. Compile a single file while the editor is open: `Build.bat AtlantisMashUpEditor Win64 Development -Project=... -SingleFile=<file>.cpp -WaitMutex`. Live Coding only when no member or header changes; otherwise ask, then restart the editor as in `CLAUDE.md`.
4. Check it in Play, on the phone size, and that a refused change leaves the screen correct.

## The hero picture in the bag (`HeroPreview.cpp`, `SHeroPreviewView` in `PlayerHud.cpp`)

- A hidden copy of the hero stands 30,000 cm below the level, dressed by `UHeroGear` (always the full detail model), lit by its own lights (own lighting channel) and a plain wall behind it; a scene capture draws it into a render target that the window shows.
- It is drawn only when something changes: the window opens, the worn gear changes (`FPlayerHud::SetLook`), or the player turns, tilts or zooms. Never every frame; the smooth turn after the wheel uses a ticker only while it moves.
- Controls: hold the mouse and move up or down to tilt, wheel to turn, sliders for Turn, Tilt and Zoom, Reset view. The B key opens and closes the bag.
- Tuning without a rebuild (console, then turn the hero once): `ap.PreviewEV` (exposure, higher is darker) and `ap.PreviewLight` (brightness of the lights).
