# ARPG Design Workbench

A single-file web app (`index.html`) for comparing your ARPG design against reference games. Open it straight from disk in any modern browser; it works offline and saves to `localStorage` (key `arpgwb.state.v1`).

## Tabs
- **Summary**: top 2 matches with per-dimension explanations, top 2 design risks, comparison table of my configuration beside selected references (auto: top 2, or pick your own).
- **Reference Games**: one entry per game. Add by name + link (status "not researched", empty dimensions). Edit name, link, platforms, year, status and, per dimension, note / 0-100 score / source URL / subjective-or-verified flag. Editing content sets status to "user-edited" unless you pick a status yourself.
- **My Game**: name, pitch, configuration readout, items/gear (add/edit/delete), plans, strategies, other notes.
- **Scoring & Weights**: formulas, weights (0-3), full ranking.
- **Conflicts**: fired rule-based conflicts, separate list of general recommendations, table of all rules and their state.
- **AI Prompt**: category, prompt text + JSON (schema `arpg-workbench.prompt/v1`, validated before display), Copy Prompt, Saved Ideas.
- **Data**: Export JSON, Import JSON (validated; nothing changes on error), Reset to Defaults (with confirmation).

The parameter panel (Target Platform and six sliders) is always visible on the left (top on mobile).

## Scoring
- Every dimension uses 0-100. My values come from the sliders:
  - Progression Pacing = 0.7 × Campaign Speed + 0.3 × Auto-Play
  - Quest/Loop Design = 0.8 × Auto-Play + 0.2 × Campaign Speed
  - Itemization/Sinks = 0.6 × Upgrade Risk + 0.4 × Trade Freedom
  - Monetization Friction = Monetization Stance
  - Community Lessons = 0.5 × Monetization + 0.3 × Upgrade Risk + 0.2 × Auto-Play
- Dimension similarity = 100 − |mine − reference|. Match = Σ(weight × similarity) / Σ(weight), over dimensions the reference has scored.
- Platform Fit: 100 if the reference lists the target platform (Cross-Play: 100 for both PC and Mobile, 50 for one).
- Default weights: Progression 1, Quest 1, Itemization 1, Monetization 1.5, Community 0.5, Platform 0.5.

## Conflict rules
| id | condition | severity |
|---|---|---|
| free-trade-full-auto | Trade Freedom ≥ 70 and Auto-Play ≥ 70 | High |
| destruction-aggressive-monetization | Upgrade Risk ≥ 70 and Monetization ≥ 70 | High |
| fast-progression-thin-endgame | Campaign Speed ≥ 70 and Endgame Content Depth ≤ 35 | Medium |

Recommendations (platform fit, bound gear with destruction, closest reference with high community friction, too little reference data) are shown separately and labeled as recommendations, not conflicts.

## Sample data
The six pre-populated games are **not researched**. Notes and sources are empty. Their scores are a *subjective sample, not verified*, there only so similarity has something to compare.

## Researched data
Two entries have status **researched** and show a **Real data** badge: *Diablo II: Resurrected* (2021) and *Path of Exile* (2013). Every dimension has a note, a public source URL and a flag (`verified` when a public source supports the claim, `subjective` for my own judgement). Each score is my placement of the sourced facts on the 0-100 scale, and the note says how it was placed. Entry-level notes (platforms, Diablo II mobile status, Path of Exile 2) are in the optional `notes` field.

There is no official Diablo II mobile version; Blizzard's mobile Diablo is Diablo Immortal, which keeps its own sample entry.

Saved states from before this change get the two researched entries added once on load (`seededResearch` records it), so deleting them later sticks. Imported files are not changed.

## Code layout
One inline script with namespaced modules: `ARPGWB.Model`, `ARPGWB.Scoring`, `ARPGWB.Conflicts`, `ARPGWB.Prompt` (pure, no DOM, between the `PURE-CORE` markers) and `ARPGWB.Store`, `ARPGWB.UI`, `ARPGWB.App` (DOM).

## Tests
- `node --test tests/core.test.js`: unit tests for the pure functions (extracted from `index.html`). No dependencies.
- `node tests/acceptance.e2e.js`: browser acceptance checks via Playwright + Chromium, opened from `file://` with the network off.
