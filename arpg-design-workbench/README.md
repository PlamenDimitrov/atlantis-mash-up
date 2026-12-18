# ARPG Design Workbench

An Angular app for comparing your ARPG design against reference games. It is mobile-first (bottom tab bar on phones, a top bar on wide screens) and saves to `localStorage` under the key `arpgwb.state.v1`. The key and data shape are the same as the old single-file version, so existing saved data still loads.

## Run it

```powershell
cd arpg-design-workbench\app
npm install
npm start
```

Open http://localhost:4200 (or the port `ng serve` prints). Use `npm run build` for a production build in `app/dist/app/`. The build uses ES modules and hash URLs, so serve `dist` with any static server. Opening `index.html` by double-click will not load the modules.

Angular 21 is used because the current Node install (v22.14) is too old for Angular 22, which needs Node 22.22.3 or newer.

## Pages

- **Summary**: closest reference, the top 2 matches, the top 2 design risks, and a comparison table (choose the games to show).
- **Games**: a table of every reference game with search, add, edit and delete. Edit opens the game page.
- **Game page** (`#/games/<id>/<tab>`): a game switcher at the top. Switching game keeps the current tab and reloads it for the new game. Tabs:
  - **Heroes**, **Item Facts**, **Upgrade System**, **Potions**: sourced facts for that game. Add a fact (a verified fact needs a source URL) or delete one.
  - **Item Catalog**: the scraped item list for the game, with type, category, search and sort filters.
  - **Scores**: the 0-100 score, flag, source and note for each comparison dimension.
  - **Details**: name, link, platforms, release year, status and notes. Also delete the game.
- **My Game**: name, pitch, design sliders and target platform, items and gear, and plans, strategies and notes.
- **Rules**: scoring formulas, dimension weights, the ranking, the fired conflicts and recommendations, and all conflict rules.
- **Prompt**: the AI prompt text and JSON for a category, validated against the schema, with Copy and saved ideas.
- **Data**: export JSON, import a validated JSON file (nothing changes on error), reset to defaults.

## Scoring

- Every dimension uses 0-100. My values come from the sliders:
  - Progression Pacing = 0.7 × Campaign Speed + 0.3 × Auto-Play
  - Quest/Loop Design = 0.8 × Auto-Play + 0.2 × Campaign Speed
  - Itemization/Sinks = 0.6 × Upgrade Risk + 0.4 × Trade Freedom
  - Monetization Friction = Monetization Stance
  - Community Lessons = 0.5 × Monetization + 0.3 × Upgrade Risk + 0.2 × Auto-Play
- Dimension similarity = 100 − |mine − reference|. Match = Σ(weight × similarity) / Σ(weight), over the dimensions the reference has scored.
- Platform Fit: 100 if the reference lists the target platform (Cross-Play: 100 for both PC and Mobile, 50 for one).
- Default weights: Progression 1, Quest 1, Itemization 1, Monetization 1.5, Community 0.5, Platform 0.5.

## Conflict rules

| id | condition | severity |
|---|---|---|
| free-trade-full-auto | Trade Freedom ≥ 70 and Auto-Play ≥ 70 | High |
| destruction-aggressive-monetization | Upgrade Risk ≥ 70 and Monetization ≥ 70 | High |
| fast-progression-thin-endgame | Campaign Speed ≥ 70 and Endgame Content Depth ≤ 35 | Medium |

Recommendations (platform fit, bound gear with destruction, closest reference with high community friction, too little reference data) are listed separately and labelled as recommendations, not conflicts.

## Code layout

- `app/src/app/core/workbench-core.js`: the pure logic (model, scoring, conflicts, prompt, researched data). It has no DOM access and sits between the `PURE-CORE` markers. The unit tests run it in Node.
- `app/src/app/services/workbench.store.ts`: signal-based state, localStorage, all create/update/delete operations, import and export.
- `app/src/app/services/ui.service.ts`: toast and confirm dialog.
- `app/src/app/pages/`: one component per page. Game tabs are `game-*.tab.ts`; the Heroes, Item Facts, Upgrade System and Potions tabs share `game-topic.tab.ts`.
- `app/src/app/shared/`: match and issue cards, formatting helpers.
- `app/src/app/app.routes.ts`: routes. Pages are lazy-loaded.
- `app/src/styles.css`: all styles (light and dark, responsive tables that become cards on phones).
- `app/public/item-catalog.js`: generated item catalog (loaded as a plain script). Do not hand-edit it.

## Item catalog

`app/public/item-catalog.js` is generated. Sources: Blizzard's classic Diablo II: Lord of Destruction item pages (the archived mirror at classic.hiveworkshop.com, since classic.battle.net no longer resolves) and poedb.tw (Path of Exile 1). The poewiki data API was not used because it sits behind a bot check.

To rebuild: download the pages into a folder (`pages/d2/<normal|exceptional|elite>/*.shtml`, `pages/poe/<Class>.html`), then from this folder:

```powershell
python tools\parse_d2.py pages\d2 d2_items.json
python tools\parse_poe.py pages\poe poe_items.json
python tools\parse_d2_special.py pages\d2x d2_special.json
python tools\parse_d2r_runewords.py p24.html p26.html d2r_runewords.json
python tools\build_catalog.py d2_items.json poe_items.json app\public\item-catalog.js <date> d2_special.json d2r_runewords.json
```

Limits: Diablo II base, unique, set and classic runeword values are Lord of Destruction era (patch 1.11). Resurrected 2.4 changed some set bonuses, which are not reflected. The catalog has no Diablo Immortal items, so its Item Catalog tab says there is none.
