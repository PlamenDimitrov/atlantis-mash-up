# muspace: Game Idea Blueprint (high level)

_Status: draft v0.1 · Owner: Plamen_

## 1. Vision in one paragraph

An original mobile MMORPG in the classic "grind, gear up, fight together" action-RPG genre. Players level a hero, hunt monsters across an open map, chase better gear, and meet in large real-time group fights. The goal is gameplay that stays smooth and fair even when 40 to 50 players clash in one spot, which is exactly where older mobile MMO servers start to lag.

## 2. What makes it different

- **Fights that don't lag at scale.** The server is designed from day one for dense group combat (40 to 50+ players in one area), batching and prioritising updates instead of sending one message per action.
- **The server is the only source of truth.** Every hit, heal, drop and trade is validated on the server. The client only shows what the server decided. This keeps combat fair and blocks most cheating.
- **Strong consistency where it matters.** Items, currency, trades and progression are stored with full transactional (ACID) guarantees, so nothing is duplicated or lost.
- **Built from scratch and fully owned.** No code, names, lore or assets from existing games. Existing open-source servers are studied only to learn where the bottlenecks are. The engine and the game are Plamen's own work and license.

## 3. What already exists

- **A map** (the first playable world area).
- **Four playable classes:**

| Class | Role | Play style (first idea) |
|---|---|---|
| Warrior | Front-line tank / melee damage | Holds the line, absorbs damage, crowd control up close |
| Shooter | Ranged physical damage | Kites, focuses single targets, high mobility |
| Medic | Support / healer | Heals, buffs, revives, keeps groups alive in big fights |
| Magician | Ranged magic damage / area control | Area spells, debuffs, strong against packed groups |

The four roles naturally form a party: one holds, two deal damage, one sustains. Big fights then become about composition and positioning, not just gear.

## 4. Core gameplay loop

1. **Hunt:** fight monsters on the map for experience and loot.
2. **Grow:** level up, spend stat/skill points, upgrade and enhance gear.
3. **Group:** form parties and guilds for harder zones and bosses.
4. **Clash:** real-time events such as world bosses, guild battles, and open PvP zones, where 40 to 50 players meet.
5. **Trade and progress:** player economy for items and materials, then back to step 1 with stronger goals.

## 5. Real-time events (first ideas)

- **World boss:** scheduled boss on the map; many players fight at once, rewards by contribution.
- **Guild vs guild battle:** timed objective fight between guilds.
- **Open PvP zone:** high-risk, high-reward area.
- **Arena / small-team PvP:** short, fair matches for skill testing.

These events are the stress test for the server: they are where performance and fairness are proven.

## 6. Technical pillars (detail lives in `research/tech-stack/`)

- **Authoritative real-time server:** fixed server tick, all combat resolved server-side, clients send inputs and receive state.
- **Smart networking for crowds:** batch updates per tick, send only what each player can see (area of interest), compress and prioritise what matters most (nearby enemies, your party).
- **Two kinds of data:**
  - *Hot state* (positions, HP, cooldowns) lives in server memory for speed.
  - *Durable state* (inventory, currency, character, trades) goes to a transactional database such as PostgreSQL, with careful caching that never lets the cache disagree with the truth.
- **Measure first:** load-test bots that simulate 50+ player fights from early on, so bottlenecks are found by measurement, not guesswork.

## 7. How it gets built

- **AI-heavy development, human-tuned.** AI writes most of the routine code; Plamen designs the architecture, reviews, and personally experiments on the critical paths (tick loop, networking, database writes, combat math).
- **Learning is a goal too.** Each tech choice is documented with its trade-offs so the project doubles as a learning record.
- **Small playable slices.** Each milestone ends with something you can log into and test.

## 8. Rough milestones

1. **Tech spike:** pick the server stack; prototype a tick loop with 50 bots fighting in one area and measure.
2. **Vertical slice:** one map, the 4 classes with a few skills each, monsters, loot, saving to the database.
3. **Group play:** parties, chat, first world boss event.
4. **Economy:** inventory, trading, gear upgrades, all fully transactional.
5. **Large events:** guild battles and PvP zones, load-tested at target player counts.
6. **Closed test** with real players.

## 9. Ground rules

- Original names, lore, art, music and UI only.
- Genre mechanics (levels, classes, gear, group fights) are fair to use; specific content from other games is not.
- Plamen is the creator and license holder of the engine and the game.

## 10. Open questions

- Game world name, setting and story tone?
- Target platforms: Android first, iOS, or both? Which client engine?
- Monetisation model (if any)?
- Target players per server/shard, and per map?
- PvP rules: open world everywhere, or only in set zones and events?
