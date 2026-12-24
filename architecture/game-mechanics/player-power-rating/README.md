# Player Power rating

**Status: the first formula and the leaderboard are built (2026-12-24), the rest is open.** `[ ]` means not done. An agent may pick the next open task in order. Tick it `[x]` with the date when it works in a running build, and keep the "What is built" section true.

## The idea

**Power** is one number that sums up how strong a hero is. The player sees it grow with every upgrade. Later the game can use it to recommend maps, gate content and help PvP matchmaking.

Many games in our genre have one:

- **MU Immortal:** the server sends a `fight` attribute. The client Lua uses it in three places:
  - gates: `CombatPowerCondition` compares it with a required number (`>`, `>=`, `==`, `<=`, `<`);
  - the rank list: `ResFightValueRanks`;
  - team and player info: `fightValue`.

  Source: `arpg-design-workbench/real game code/MU Immortal client lua/gameplay/condition/combatpowercondition.lua`.
- **Lineage 2M** calls it Combat Power.
- **Diablo Immortal** has Combat Rating plus Resonance. It recommends a rating per difficulty and matches Battlegrounds by a separate win/loss rating.

## Rules

1. **Only the server calculates Power.** The client only shows the number it receives.
2. **Power follows real strength.**
   - Now (workbench to-do 32): `Power = 0.7 × DPS + 0.3 × attack`, single target without armor. Defense does not count yet.
   - Planned before that, still an option: `Power ≈ k × √(offense × defense)`.
   - `offense` is the expected damage per second: average damage × hit chance × attacks per second, plus skills once they count.
   - `defense` is effective health: health × `(100 + armor) / 100`.
   - If the formula overrates one stat, players stack that stat and the number lies. Check it against kill times on a training dummy, not by feel.
3. **Recalculate on change only:** gear, level, attributes, skills. Never per tick.
4. **Paid items must not raise Power used for PvP.** Diablo Immortal's backlash came from rating that could be bought.
5. **Soft gates before hard gates.** Below the recommended Power the player is warned, and may later deal less damage and take more. The player is not locked out.
6. **PvP matchmaking does not use Power alone.** It uses a skill rating from wins and losses (Elo or Glicko), with Power as a bracket or with normalised stats.
7. **Remember the player count.** With 40 to 50 online, strict brackets are often empty. Brackets start wide and widen while a player waits.

## Tasks

### Phase 1: the number

- [ ] **Formula on the server.**
  - One function in the backend, for example `PowerFormula.of(hero stats)`, with the rule 2 formula and `k` chosen so a new hero is about 100 to 300.
  - A unit test with two or three example heroes.
- [ ] **Store it.**
  - A `power` column on `hero` (next free Flyway migration).
  - Updated whenever stats change: gear worn or removed, level up, attributes.
- [ ] **Send it.**
  - Add `power` (`u32`) to `Vitals` in `server/protocol/messages.json`, raise the protocol version, and regenerate `Protocol.java` and `GameProtocol.h`. Never edit those two by hand.
  - Update `architecture/server/communication/` if it lists the message sizes.
- [ ] **Show it on the HUD.**
  - The Power value next to the hero's stats in `PlayerHud`.
  - When it rises, a short "+N Power" pop-up.
  - Any debug view goes in a debug menu tab.
- [ ] **Check the formula.**
  - Kill time on a training dummy for 3 heroes at different Power levels.
  - Double the Power should take clearly less time.
  - Write the numbers in this file.

### Phase 2: recommendations

- [ ] **Recommended Power per spot.**
  - A field on mob spots (database plus `MobSpot`).
  - The map and minimap show it next to `N+ LVL`.
- [ ] **Soft warning.** Walking into a spot far above the hero's Power shows a warning. No lock, no penalty yet.
- [ ] **Quest info.** The quest Info window shows recommended Power next to the recommended level (`quest.min_level`).

### Phase 3: social

- [x] **Rank list** (2026-12-24, not played yet): the top 50 by Power, all or of one class, and the own place.
- [ ] **Power in other heroes' info** when the player taps them, and in party info.
  - Sent on request, not in every `Actor`, to keep traffic low.

### Phase 4: gates and PvP (decide with the user before starting)

- [ ] **Penalty below recommended Power** (Diablo Immortal style): damage dealt and taken scale with the gap. Numbers to be decided.
- [ ] **Hard gates**, for special maps or events only, if the user wants them.
- [ ] **PvP skill rating**:
  - an Elo or Glicko value per hero, stored on the server;
  - matchmaking by rating within wide Power brackets that widen while waiting.
- [ ] **PvP normalisation option:** stats flattened in some modes, as in Guild Wars 2 structured PvP. Decide per mode. The workbench table `pvp_modes` lists the reference games' modes.

## Open questions (for the user)

- Should items from the shop ever count toward Power?
- How is Power shown: on the HUD all the time, or only in the hero window?
- How hard may the below-recommended penalty be?

## What is built

- **Formula:** `Power.java`. Attack is the most a normal hit does (gear, attributes, passives). DPS is the average hit × hit chance × hits per second × the double and fatal chances. Skills, the Rifle's second weapon and the Medic's drone do not count.
- **Server:** `LeaderboardController.java`, `GET /game/api/leaderboard?hero=<id>`. Worked out from the database at most every 10 s; bots are left out. Nothing is stored and nothing goes over the game connection.
- **Client:** `Leaderboard.cpp`, opened with MENU > RANKS left of the minimap. Picture without Play: `Atlantis.RanksShot`.
- **Phones:** the gateway (`wsm/Gateway.cs`) does not let this address through yet, nor `/game/api/monsters`, `/skills` and `/upgrades`.
