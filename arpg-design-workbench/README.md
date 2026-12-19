# ARPG Design Workbench

An Angular app with an embedded SQLite database. It keeps reference games, their heroes and their items.

## Run it

Two processes: the API (SQLite) and the app.

```powershell
cd arpg-design-workbench\app
npm install
npm run api      # terminal 1: API on http://localhost:4310, database in server\data\workbench.db
npm start        # terminal 2: app on http://localhost:4200, /api is proxied to the API
```

Without the dev server, build the app and let the API serve it on port 4310:

```powershell
npm run build
npm run api      # open http://localhost:4310
```

The database file is created on first run. It starts with three researched games (Diablo II: Resurrected, Path of Exile, Diablo Immortal) and no research notes.

## Pages

- **Games**: list of games with search, add, copy and delete. Click a row to open it.
- **Game page** (`#/games/<id>/<tab>`), with a game switcher and three tabs:
  - **Heroes**: name, class, description, primary attribute (STR, AGI, DEX, VIT or INT).
  - **Items**: name, hero (class), damage min and max, options (one per line), description.
  - **Details**: name, link, platforms, release year, status and notes. Also copy and delete the game.

Copying a game duplicates its heroes and items. The copy is named "<name> (copy)", and each copied item points to the copied hero.

## Data

- Database: `server/data/workbench.db` (SQLite, one file). The AI can query it directly, for example with the `sqlite3` command or Python's `sqlite3` module.
- Tables: `games`, `heroes` (game_id), `items` (game_id, hero_id). Deleting a game deletes its heroes and items. Deleting a hero keeps its items with no hero.
- API (JSON): `GET/POST /api/games`, `GET/PUT/DELETE /api/games/:id`, `POST /api/games/:id/copy`, `GET/POST /api/games/:id/heroes`, `GET/POST /api/games/:id/items`, `PUT/DELETE /api/heroes/:id`, `PUT/DELETE /api/items/:id`.
- Validation errors come back as HTTP 400 with `{ "errors": [...] }`.
- The only browser storage left is the sidebar state (`arpgwb.ui.sidebarCollapsed`).

## Code layout

- `server/server.mjs`: API, schema, seed data and static file serving. Uses Node's built-in `node:sqlite` (Node 22.13 or newer).
- `app/src/app/services/workbench.store.ts`: API client and the game, hero and item types.
- `app/src/app/pages/`: games list, game page, and the heroes, items and details tabs.
- `app/proxy.conf.json`: forwards `/api` to the API during `npm start`.
