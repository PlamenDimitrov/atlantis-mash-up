# Balance manager

A small web page for looking at the game's balance numbers, the event logs, and the balance changelog.
No install, no build. Plain HTML, CSS and JavaScript.

## How to open it

1. Double-click `index.html` (Chrome or Edge work best).
2. Click **Open data folder** and pick the `data` folder that sits next to `index.html`.
   You can also drag the `data` folder onto the page.

Nothing leaves your computer. The page only reads the files you pick.

The three tabs:

- **Balance**: every balance table, with search across all tables and click-to-sort columns.
- **Analysis**: charts built from the event logs (damage per cause, drops per monster, kills per class, and so on), a map filter, and a "Custom breakdown" where you pick any event type and field.
- **Changelog**: `CHANGELOG.md`, nicely formatted.

## What goes in `data/`

| What | Format | Example |
|---|---|---|
| Balance tables | `.json` (Unreal DataTable "Export as JSON") or `.csv` (Unreal "Export as CSV") | `balance/classes.json`, `balance/drops.csv` |
| Event logs | `.jsonl`: one JSON event per line, one file per map plus `global.jsonl` | `logs/desert_town.jsonl` |
| Changelog | `CHANGELOG.md` | `CHANGELOG.md` |

The file name becomes the table or log name. All files in `data/` right now are **sample data** so you can see how it works; replace them with real exports when the game produces them.

An event is any JSON object. The ready-made charts look for these fields:

```json
{"t":"2026-12-15T20:01:02Z","map":"desert_town","type":"damage","source":"Warrior#101","sourceClass":"Warrior","target":"SandScorpion#3","cause":"Cleave","amount":142,"crit":false}
{"t":"2026-12-15T20:01:03Z","map":"desert_town","type":"drop","actor":"SandScorpion","item":"Gold","qty":5,"looter":"Warrior#101"}
{"t":"2026-12-15T20:01:03Z","map":"desert_town","type":"kill","killer":"Warrior#101","killerClass":"Warrior","victim":"SandScorpion#3","victimType":"SandScorpion"}
```

Other event types (`heal`, `death`, `trade`, `login`, ...) also work, and "Custom breakdown" can group any field.

## Tracking balance changes with git

Balance files are plain text, so git shows exactly which number changed, when, and why.
A simple routine for each balance change:

1. Change the numbers (in Unreal, then re-export the DataTable into `data/balance/`).
2. Add a line to `CHANGELOG.md`: what changed, why, and what you expect to see in the logs.
3. Commit both together with a short message, for example `Balance: FlameBurst 240 -> 210`.
4. After the next play test, open the Analysis tab and check whether the logs moved the way you expected.

## Optional: open through a local web server

If you start a small web server in this folder (for example `python -m http.server`) and open
`http://localhost:8000`, the page loads the files listed in `data/manifest.json` automatically, so you can skip the folder picker.
Keep that list up to date if you use this.
