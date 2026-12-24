// Syncs Atlantis MashUp's current architecture, story, hosting, roadmap, TODOs,
// heroes, items, skills, types, stat progress, talent trees, and research into workbench.db (game_id = 10).
// Run: node arpg-design-workbench/server/import-atlantis.mjs
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { openDb } from './db.mjs';

const here = path.dirname(fileURLToPath(import.meta.url));
const dbFile = process.env.WORKBENCH_DB || path.join(here, 'data', 'workbench.db');
const db = openDb(dbFile);
const now = new Date().toISOString();

// Find or create AtlantiX Online (id 10 in current DB)
let game = db.prepare("SELECT * FROM games WHERE id = 10 OR name LIKE 'Atlanti%' ORDER BY id LIMIT 1").get();
if (!game) {
  const r = db.prepare('INSERT INTO games (name, link, platforms, release_year, status, notes, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?)')
    .run('AtlantiX Online', 'https://github.com/PlamenDimitrov/atlantis-mash-up', JSON.stringify(['Android', 'PC (Editor)']), 2026, 'user-edited', '', now);
  game = db.prepare('SELECT * FROM games WHERE id = ?').get(Number(r.lastInsertRowid));
}
const GID = game.id;

const SECTIONS = [
  {
    category: 'Vision & Story',
    title: 'Story: The Broken Clock & 8 Ages (Levels 0–700)',
    status: 'decided',
    summary: 'In the heart of Atlantis stood a giant bronze clock controlling time. It shattered across centuries; heroes travel age to age to rebuild it. The Medic travelled back from the future with damaged machines (only her drone still works).',
    sortOrder: 10,
    content: [
      {
        label: 'World Progression — 8 Cities / Maps (All 8 maps built in UE & Server)',
        table: {
          headers: ['Levels', 'City / Map', 'Age', 'Boss'],
          rows: [
            ['0–100', 'Land City (Warrior & Medic start)', 'Greek myths', 'Cetus'],
            ['0–100', 'Poseidonia (Water City 1; Rifle & Mage start)', 'Sunken Greece', 'Kraken'],
            ['100–200', 'The Under-Labyrinth (Dungeon)', 'Bronze machines', 'Bronze Giant / Talos'],
            ['200–300', 'Cinder Forum', 'Rome under a volcano', 'Gladiator of Ash'],
            ['300–400', 'Ravnsfjord', 'Vikings', 'Frost Serpent'],
            ['400–500', 'Hinokawa', 'Samurai Japan, first guns', 'Demon Shogun'],
            ['500–600', 'Port Mercy (Water City 2)', 'Sunken pirate port', 'Ghost Captain'],
            ['600–700', 'Meridian', 'City of clocks (~1800)', 'The Clockmaker']
          ]
        }
      },
      {
        label: 'Gear Themes by Age (No modern or automatic guns)',
        table: {
          headers: ['Age', 'Rifle', 'Warrior', 'Medic', 'Mage'],
          rows: [
            ['Greece', 'Slingshot, Greek crossbow', 'Wooden → Bronze sword', 'Herbs, bandages, drone', 'Oracle'],
            ['Rome', 'Heavy crossbow', 'Gladius', 'Legion surgeon', 'Fire priest'],
            ['Vikings', 'Hand cannon', 'Viking sword', 'Rune healer', 'Rune caster'],
            ['Japan', 'Matchlock', 'Katana', 'Acupuncture, alchemy', 'Spirit seals'],
            ['Pirates', 'Flintlock & pistol', 'Cutlass', "Ship's surgeon", 'Storm caller'],
            ['~1800', 'Long rifle, clockwork', "Officer's sabre", 'Future machines repaired', 'Star & time magic']
          ]
        }
      }
    ]
  },
  {
    category: 'Architecture & Hosting',
    title: 'Hosting, Network & Infrastructure',
    status: 'decided',
    summary: 'Server-authoritative architecture designed for ~300 players on one VPS first, optimized for low mobile traffic and 40–50+ player crowd fights.',
    sortOrder: 20,
    content: [
      { label: 'Hosting Setup', value: '1 VPS (Java 25 + PostgreSQL 17 together) for first ~300 players' },
      { label: 'Game Transport (2026-12-23)', value: 'TCP only — Secure WebSocket on port 443 (UDP being dropped)' },
      { label: 'Login & Admin', value: 'HTTPS (Spring Boot MVC) on port 443; SSH keys only' },
      { label: 'Database Isolation', value: 'PostgreSQL never exposed to internet; fixed Java & PG memory limits' },
      { label: 'Backups', value: 'Encrypted off-VPS daily full dump (14d) + continuous WAL log (14d)' },
      { label: 'Provider Portability', value: 'No vendor lock-in; dedicated CPU cores preferred; test restore before launch' },
      {
        label: 'When to Scale Up',
        items: [
          'DB slows the game loop → move PostgreSQL to its own dedicated server',
          '99% tick time > 10 ms → profile cause first, then upgrade CPU',
          'More players than 1 server holds → add 2nd game server; login routes the phone'
        ]
      }
    ]
  },
  {
    category: 'Architecture & Hosting',
    title: 'Tech Stack & Codebase Structure',
    status: 'built',
    summary: 'Original codebase built from zero with strict server authority, generated binary protocol, and automated Blender → Unreal asset pipeline.',
    sortOrder: 30,
    content: [
      { label: 'Client Engine', value: 'Unreal Engine 5.9 (Android-first, Mobile + Scalable, Slate C++ UI)' },
      { label: 'Backend Server', value: 'Java 25 LTS + Spring Boot 4.2 + PostgreSQL 17 + Flyway (V1–V52)' },
      { label: 'Wire Protocol', value: 'Custom compact binary generated from server/protocol/messages.json' },
      { label: 'Admin & Ops', value: 'Angular 22 Admin UI (port 4215) + C# Windows Server Manager (WSM)' },
      { label: '3D Asset Pipeline', value: 'Blender 5.3 scripts → FBX (LOD0/1/2, 1–2 materials, <=1024px palette)' },
      { label: 'Event-Driven Rule', value: 'No per-frame gameplay Tick in client; 20 Hz fixed server world loop' }
    ]
  },
  {
    category: 'Combat & Systems',
    title: 'Combat Timing & Damage Formula',
    status: 'built',
    summary: 'Turn-based action clock per hero with independent offhand/summon timers, physical vs. magic mitigation, and distinct visual damage kinds.',
    sortOrder: 40,
    content: [
      { label: 'One Action at a Time', value: 'Turn = 1600 ms × 100 / attack_speed (cast time 300 ms scales; cooldowns do not)' },
      { label: 'Spell Queue', value: '1 waiting slot (Session.waiting), fires before next basic hit (expires 0.5 s)' },
      { label: 'Independent Clocks', value: 'Attack Drone (2.2 s), Skeleton Archer (2.8 s), Warrior Weapon Bounce (280 ms/leg)' },
      { label: 'Roll & Mitigation', value: 'Roll 83.5%–100% of max × 100 / (100 + armor or magic_armor)' },
      {
        label: 'Damage Types (Built & Visualized)',
        table: {
          headers: ['Kind', 'Rule', 'Color', 'Scope'],
          rows: [
            ['Normal (Phys / Magic)', 'x1 (STR/AGI → Armor; ENE → Magic Armor)', '#FFE066 Yellow', 'PvE & PvP'],
            ['Double', 'x2 damage', '#38F2FF Ice Blue', 'PvE & PvP'],
            ['True Strike', 'Effect TBD (starts at 0%)', '#F4F8FF Silver', 'PvE & PvP'],
            ['Fatal', 'x3 damage', '#FF3B30 Orange-Red', 'PvE & PvP'],
            ['Poison / Burn / Bleed', 'DoT ticks over time', '#7CFF3B Venom Green', 'Mob spells / future'],
            ['Pure', 'Ignores all armor; shown beside normal ‹N›', '#E056FD Violet', 'PvP only']
          ]
        }
      }
    ]
  },
  {
    category: 'Combat & Systems',
    title: 'Gear, Sets, Rarity & +N Upgrades',
    status: 'built',
    summary: 'Grade 1 Water Set built with 16×40 inventory grid, 80-slot shared vault, rare x1.5 drops, set bonuses, and +0..+15 upgrades with safe levels and free transfer.',
    sortOrder: 50,
    content: [
      { label: 'Inventory & Vault', value: '16×40 grid backpack (items 1×1 to 2×2 / 1×3); 80-slot city vault' },
      { label: 'Grade 0 vs Grade 1', value: 'Grade 0 = base leather (never an instance). Grade 1 = Water Set' },
      { label: 'Rare Items', value: 'x1.5 dmg/armor, sliding water-ripple glow; 20% elite / 50% boss drop' },
      { label: 'Set Bonus (Same Grade)', value: '2pc +30%, 3pc +35%, 4pc +40%, 5pc +45%, 6pc +50%, 7pc +60%' },
      { label: 'Upgrade Cap & Bonus', value: '+15 per grade (G1→+15, G2→+30); +5% base stat per level' },
      { label: 'Safe Levels & Pity', value: 'Safe every +3 (+3,+6,+9,+12,+15); guaranteed streak after X fails in range' },
      { label: 'Upgrade Stones', value: 'Weapon & Armor Stones (tradable, stackable); salvage rare = 1 stone; monster drop cap 30/day' },
      { label: 'Free Transfer', value: '+N level & fail count transfer free to same class + slot (respects cap)' }
    ]
  },
  {
    category: 'World & Progression',
    title: 'Leveling Pace (Phase 1 Cap: 700) & Boss Rules',
    status: 'planned',
    summary: 'Phase 1 caps at level 700 with daily level limits so progression stays steady without multi-day walls. Bosses take ~40s to kill so PvP/PK contests can happen.',
    sortOrder: 60,
    content: [
      {
        label: 'Target Leveling Pace (Phase 1)',
        table: {
          headers: ['Level Band', 'Target Pace', 'Notes'],
          rows: [
            ['1 → 50', '3 hours', 'Starting cities (Land City / Poseidonia)'],
            ['50 → 100', '2–3 days', 'Starting cities + quests'],
            ['100 → 150', '~10 days', 'The Under-Labyrinth'],
            ['150 → 200', '15 days', 'The Under-Labyrinth'],
            ['200 → 400', 'Max 2 levels / day', 'Hard daily cap even on strongest boss'],
            ['400 → 700 (Plus)', '1 level / day', 'Plus subscription (+10% exp + perks)'],
            ['400 → 700 (Free)', '1 level / 1.5 days', 'Confirm exact free vs Plus rate']
          ]
        }
      },
      { label: 'Boss Kill Time Target', value: '~40 seconds for strong players (allows PK + revive + return contest)' },
      { label: 'Mob Encounter Tiers', value: 'Mobs (best XP/h, 11/camp, 2s respawn), Elites (40–50s, 30% boss pool), Bosses (highest coins + full pool)' },
      { label: 'Level-Gap Rule (Planned)', value: 'Bonus/penalty by level gap so players farm spots near their own level' }
    ]
  },
  {
    category: 'Combat & Systems',
    title: 'Hero Stats Redesign & Skills Status',
    status: 'in-progress',
    summary: 'Attribute points (5/level) will gate gear via Agility while giving Rifle a real DPS vs. HP/regen choice. All 4 classes will get full redesigned skill sets.',
    sortOrder: 70,
    content: [
      { label: 'Current Built', value: '5 pts/lvl (start 70 main, 50 other); flat 1500 HP; no gear requirements; 3×8 placeholder skill tree (V40)' },
      { label: 'Planned Stat Growth', value: '+20 HP/lvl all; STR gives +10 HP & +0.1 HP/s in-combat regen for Rifle (+4 HP Warrior, +5 Mage/Medic)' },
      { label: 'Planned Agility Scaling', value: 'Warrior/Mage/Medic: +0.2 spd, +0.1 armor; Rifle: +1 dmg, +0.025 spd, +0.025 armor' },
      { label: 'Item Agility Gate', value: 'Need = start + 25% of pts (W/M/Md) or 50% (Rifle) at item level' },
      { label: 'Skill Redesign Goal', value: 'Replace flat-5000 grenade & placeholder passives; balance via simulated quest/farm run' }
    ]
  },
  {
    category: 'World & Progression',
    title: 'Auto Play, Quests, Event Log & Power Rating',
    status: 'in-progress',
    summary: 'Built-in Auto-Fight and Auto-Quest eliminate third-party bots; server Event Log feeds balance & anti-cheat; Power Rating planned for gating & PvP.',
    sortOrder: 80,
    content: [
      { label: 'Auto-Fight (Built)', value: 'AUTO/MANUAL toggle (Z), 1–10 tile leash radius, casts ready spells, returns to spot' },
      { label: 'Auto-Quest (Built)', value: 'Walks to keeper, farms min-level camp if underleveled, completes 6-step class line' },
      { label: 'Auto-Farming (Planned)', value: 'Server-driven Farm Mobs / Hunt Goldens / Hunt Boss + auto-salvage spare rares' },
      { label: 'Event Log (Built)', value: 'Batched game_event table (KILL, DEATH, LEVEL, QUEST, RARE, UPGRADE, RECYCLE) + balance views' },
      { label: 'Player Power (Planned)', value: 'Server-only k × √(offense × defense); soft gates first; paid items never boost PvP Power' }
    ]
  },
  {
    category: 'Architecture & Hosting',
    title: 'Optimizations v2 — 10-Phase Scale Plan',
    status: 'planned',
    summary: 'Measured roadmap to handle 200–300+ concurrent players on a small VPS and weak mobile data connections (baseline: 71.5 pkt/s, 11.9 MB/h over UDP).',
    sortOrder: 90,
    content: [
      {
        label: '10-Phase Optimization Order',
        items: [
          '1. Measure: packet/byte/tick/DB counters + admin Network perf tab + 50/200 bot load tests',
          '2. DB Batching: in-memory HP/pos/XP/gold flushed every 5 s + batched event log',
          '3. TCP Only & Joined Messages: drop UDP, bundle up to 1,200 B, single outbox per player, TLS',
          '4. Fewer Updates: movement plans instead of steps, enter/leave AOI, no double mob HP',
          '5. Grouped Hits: batch nearby player hits 4×/sec, smooth client playback over 250 ms',
          '6. Network Speed Modes: Fast (20/s), Normal (10/s), Low (5/s) + AFK Safe Mode',
          '7. Attack Pace: attack speed cap & move-while-attacking rules',
          '8. Gates (Map Instances): prevent overcrowded farming maps, boss gate rules',
          '9. Processor: 8×8 spatial cell grid, proximity mob AI, targeted hero reload',
          '10. Fog of War: server-side view circle (~16 tiles) + cheap mobile ground fog'
        ]
      }
    ]
  }
];

const ROADMAP = [
  {
    phase: 'Phase 1: Foundation & Asset Pipeline',
    phaseOrder: 1,
    title: 'Repository, Engine, Server & Character Pipeline',
    description: 'Core UE 5.9 project, Blender 5.3 scripted hero/mob/prop pipeline with LODs, Java 25 + Spring Boot backend, Admin UI, WSM LAN gateway, and Android build.',
    doneWhen: 'Clean clone builds and runs client + server + admin UI, and connects from Android over WSM.',
    status: 'done',
    sortOrder: 10,
    steps: [
      { text: 'Git repo with LFS, .gitignore, architecture docs & CLAUDE.md rules', done: true },
      { text: 'Blender 5.3 check/export scripts & 3-LOD hero/mob/prop pipeline', done: true },
      { text: 'Java 25 + Spring Boot 4.2 + PostgreSQL 17 + Flyway backend (V1–V52)', done: true },
      { text: 'Angular 22 Admin UI (Accounts, Heroes, Items, Mobs, Map, Network)', done: true },
      { text: 'Windows Server Manager (WSM) HTTPS gateway + first Android build', done: true },
      { text: 'Generated binary protocol (messages.json → Protocol.java & GameProtocol.h)', done: true }
    ]
  },
  {
    phase: 'Phase 1: Foundation & Asset Pipeline',
    phaseOrder: 1,
    title: 'All 8 World Maps, Painted Mobs & City NPCs',
    description: 'Walk maps, Unreal levels, painted mob models, mob spells & debuffs, Boss Book, Commander Kaelen & Vault Keepers across all 8 ages.',
    doneWhen: 'All 8 cities/maps are playable with their monsters, bosses, spells, and keepers.',
    status: 'done',
    sortOrder: 20,
    steps: [
      { text: 'Land City & Poseidonia (Water City 1) with walk maps, camps, elites & bosses', done: true },
      { text: 'Under-Labyrinth (Dungeon), Cinder Forum, Ravnsfjord, Hinokawa, Port Mercy, Meridian', done: true },
      { text: 'Painted mobs with hit effects & mob spells/debuffs (V51) + Boss Book', done: true },
      { text: 'City NPCs (Commander Kaelen, Vault Keepers) & 80-slot shared vault', done: true },
      { text: 'Minimap with fog of war (RT_Fog / M_Minimap)', done: false, note: 'Blueprint steps in ROADMAP M2b' }
    ]
  },
  {
    phase: 'Phase 2: Core Combat, Gear & Upgrades',
    phaseOrder: 2,
    title: 'Inventory, Water Set, Rarity, Sets & +N Upgrades',
    description: 'Server-authoritative 16×40 inventory grid, Grade 1 Water Set, rare x1.5 drops, set bonuses, Weapon/Armor Upgrade Stones, safe levels, and free transfer.',
    doneWhen: 'Full loot → equip → salvage → upgrade → transfer loop works smoothly in Play.',
    status: 'in-progress',
    sortOrder: 10,
    steps: [
      { text: '16×40 inventory grid, item instances, hero panel, Equip Best / De-equip All', done: true },
      { text: 'Grade 1 Water Set + Revolver, Attack Drone + Skeleton Archer, Dual Swords, Shields', done: true },
      { text: 'Rare items (x1.5, sliding water glow), set bonus (+30%..+60%), recycling', done: true },
      { text: 'Upgrade Stones, +0..+15 safe levels, pity guarantee & free transfer (V46/V47)', done: true },
      { text: 'Verify Upgrade window, +N icons & keeper texts in live Play', done: false },
      { text: 'Model glow steps at +5, +9, +12, +15 (2 bits/slot in Actor/Vitals)', done: false }
    ]
  },
  {
    phase: 'Phase 2: Core Combat, Gear & Upgrades',
    phaseOrder: 2,
    title: 'Damage Types, Battle Controls & Auto Modes',
    description: 'Physical/Magic damage, roll range, Double/Fatal/True Strike/Poison/Pure visuals, mobile ActionPad, Auto-Fight, Auto-Quest, and Event Log.',
    doneWhen: 'All damage types have gameplay sources and mobile battle controls feel responsive.',
    status: 'in-progress',
    sortOrder: 20,
    steps: [
      { text: 'Physical vs Magic damage, 83.5–100% roll, 100/(100+armor) mitigation', done: true },
      { text: 'Double (x2), Fatal (x3), True Strike, Poison, Pure (PvP) visuals & protocol', done: true },
      { text: 'ActionPad (sword slide HERO/MOB), Auto-Fight (Z), 6-step quests & Auto-Quest', done: true },
      { text: 'Event Log (V33) recording kills, deaths, levels, quests, drops, upgrades', done: true },
      { text: 'Define & implement True Strike mechanic, Pure damage sources & hero magic armor', done: false },
      { text: 'Auto-Farming v2: server-owned Farm Mobs / Goldens / Boss + auto-salvage spare rares', done: false }
    ]
  },
  {
    phase: 'Phase 3: Skill Sets & Balance (Current Focus)',
    phaseOrder: 3,
    title: 'Redesign All 4 Class Skill Sets & Skill Trees',
    description: 'Replace placeholder skills (flat-5000 grenade, V40 first-guess trees) with original, balanced active, passive, and manual utility kits per class.',
    doneWhen: 'All 4 classes have distinct, fun, server-authoritative skill sets with real multipliers, ranges, mana costs, and trees.',
    status: 'in-progress',
    sortOrder: 10,
    steps: [
      { text: 'Reflect current game state, roadmap & TODOs in ARPG Design Workbench', done: true },
      { text: 'Design full skill kits for Warrior, Rifle, Mage & Medic (active, passive, utility)', done: false },
      { text: 'Move all skills onto rank-based multiplier, cast range, radius & mana cost model', done: false },
      { text: 'Unify server range, client preview & auto-approach on centitile range rule', done: false },
      { text: 'Replace V40 placeholder passive trees with final 3-branch trees per class', done: false }
    ]
  },
  {
    phase: 'Phase 3: Skill Sets & Balance (Current Focus)',
    phaseOrder: 3,
    title: 'Hero Stats Scaling & Gear Agility Requirements',
    description: 'Make Agility essential for gear & speed across all classes and give Rifle a genuine Full-Damage vs. Strength HP/Regen build choice.',
    doneWhen: 'Full-damage and balanced Rifles both farm effectively, and all-STR Warriors need Agility for higher grades.',
    status: 'planned',
    sortOrder: 20,
    steps: [
      { text: 'Attribute point reset for gold (like skill tree 500g reset)', done: false },
      { text: 'Per-class stat scaling (+20 HP/lvl, Rifle STR HP & in-combat regen, class AGI speed)', done: false },
      { text: 'item.need_agility enforced in ItemService.equip, Equip Best & Admin UI', done: false },
      { text: 'Item tooltip ("Needs X agility") & Stats window next-point preview + Auto spend', done: false },
      { text: 'Scale monster damage by level so HP/defense actually matters', done: false }
    ]
  },
  {
    phase: 'Phase 3: Skill Sets & Balance (Current Focus)',
    phaseOrder: 3,
    title: 'Simulated Balance Run, Boss 40s TTK & Leveling to 700',
    description: 'Simulate all 4 heroes through the quest/farming progression to tune spell damage share, 40s boss TTK, level-gap rules, and the 1–700 XP curve.',
    doneWhen: 'All 4 classes clear the simulated run within target variance and hit the 1–700 leveling pace.',
    status: 'planned',
    sortOrder: 30,
    steps: [
      { text: 'Build simulated progression run (optimal builds across all 4 classes)', done: false },
      { text: 'Tune spell damage share & boss HP to hit ~40s boss TTK for strong players', done: false },
      { text: 'Raise MAX_LEVEL to 700, widen MobSpot level above 255, build 1–700 XP table', done: false },
      { text: 'Implement daily leveling cap (max 2/day 200–400; 1/day Plus vs 1.5d Free 400–700)', done: false },
      { text: 'Implement level-gap damage bonus/penalty so players farm their own level tier', done: false }
    ]
  },
  {
    phase: 'Phase 4: Progression, Economy & Social',
    phaseOrder: 4,
    title: 'Grade 2+ Gear (Deep Water & Age Sets) & Player Economy',
    description: 'Add higher gear grades (x2.5–3 base stats per tier, level/agility requirements), player-to-player trading (stones & gear), and potions.',
    doneWhen: 'Players progress across multiple gear grades and trade items/stones with full ACID safety.',
    status: 'planned',
    sortOrder: 10,
    steps: [
      { text: 'Health & mana potion effects, icons & cooldowns', done: false },
      { text: 'Grade 2+ gear sets (Deep Water set for Port Mercy 500–600 & age-themed sets)', done: false },
      { text: 'Player-to-player trading & auction/market for Upgrade Stones and gear (ACID)', done: false },
      { text: 'Plus monthly subscription (+10% exp + perks, non-P2W for PvP)', done: false }
    ]
  },
  {
    phase: 'Phase 4: Progression, Economy & Social',
    phaseOrder: 4,
    title: 'Player Power Rating, Parties, Guilds & PvP',
    description: 'Server-computed Power rating, soft recommendations, rank lists, party play, guilds, boss PK rules, and skill-rated PvP.',
    doneWhen: 'Parties, guilds, Power recommendations, and fair PvP work end-to-end.',
    status: 'planned',
    sortOrder: 20,
    steps: [
      { text: 'PowerFormula on server (k × √(offense × defense)), stored & sent in Vitals', done: false },
      { text: 'Recommended Power on mob spots, quest info & soft warnings', done: false },
      { text: 'Rank lists, party system & guild system', done: false },
      { text: 'Open PvP / Boss PK rules (Pure damage, revive/return, reward attribution)', done: false },
      { text: 'Arena / Guild vs Guild events with Elo/Glicko matchmaking', done: false }
    ]
  },
  {
    phase: 'Phase 5: Scale, TCP-Only & Launch',
    phaseOrder: 5,
    title: 'Optimizations v2 (Phases 1–10) & TCP-Only Networking',
    description: 'Measure with 50→200 simulated clients, batch DB writes, drop UDP for TLS WebSocket on 443, group crowd hits, add Gates & Fog of War.',
    doneWhen: '200–300 simulated players run with 99% ticks < 10 ms and low mobile bandwidth over TCP.',
    status: 'planned',
    sortOrder: 10,
    steps: [
      { text: 'Phase 1: Server counters, admin perf tab & 50/200 client load test baseline', done: false },
      { text: 'Phase 2: 5-second batched DB saves & crash recovery test', done: false },
      { text: 'Phase 3: Mobile TCP vs UDP test, joined messages (<=1200B), TLS, remove UDP', done: false },
      { text: 'Phases 4–6: Fewer updates (AOI enter/leave), grouped hits, Fast/Normal/Low modes', done: false },
      { text: 'Phases 7–10: Attack speed cap, Gates (map copies), 8×8 cell grid, server Fog of War', done: false }
    ]
  },
  {
    phase: 'Phase 5: Scale, TCP-Only & Launch',
    phaseOrder: 5,
    title: 'Production VPS, Security, Performance & Closed Test',
    description: 'Provision VPS, lock down PostgreSQL & Admin UI login, automate encrypted off-VPS backups, verify 30 FPS on slow Android phone, and launch closed test.',
    doneWhen: 'Real players play smoothly on Android against the live VPS with verified backups.',
    status: 'planned',
    sortOrder: 20,
    steps: [
      { text: 'Add authentication/login to Admin UI before exposing anywhere', done: false },
      { text: 'Measure 30 FPS target & LOD2/cull distance on slow Android test phone (40-hero crowd)', done: false },
      { text: 'Rent VPS, configure port 443 TLS + SSH keys + PG/Java memory limits', done: false },
      { text: 'Set up encrypted off-VPS daily + WAL backups and run a verified test restore', done: false },
      { text: 'Closed beta test with real players & event-log balance/anti-cheat review', done: false }
    ]
  }
];

const TODOS = [
  // ---- OPEN QUESTIONS ----
  {
    kind: 'question', area: 'Skills & Balance', priority: 'high', status: 'new',
    title: 'How many active, passive, and manual utility skills per hero class?',
    details: 'ActionPad currently has 3 skill slots in an arc + basic sword + passives row. Need to decide the exact kit size (e.g. 3–4 actives + 1–2 manual utilities like dash/shield/heal) before building new skill sets.',
    sourceDoc: 'architecture/game-mechanics/skills/README.md'
  },
  {
    kind: 'question', area: 'Damage & Combat', priority: 'high', status: 'new',
    title: 'What should True Strike actually do?',
    details: 'True Strike has its chance column and silver-white visual (#F4F8FF), while Double is x2 and Fatal is x3. Needs its exact gameplay effect (e.g. cannot miss + ignores part of armor, or guaranteed max roll).',
    sourceDoc: 'architecture/game-mechanics/damage-types/README.md'
  },
  {
    kind: 'question', area: 'Damage & Combat', priority: 'high', status: 'new',
    title: 'How does a hero gain Pure damage (PvP) and Double / True Strike / Fatal chances?',
    details: 'Every hero starts at 0% for Double/True Strike/Fatal and 0 Pure damage. Need to decide which gear slots, rare options, upgrades, or events grant them and their caps.',
    sourceDoc: 'architecture/game-mechanics/damage-types/README.md'
  },
  {
    kind: 'question', area: 'Hero Stats', priority: 'high', status: 'new',
    title: 'What should Energy do for Warrior & Rifle, and what is the attack speed cap?',
    details: 'Energy is open for Warrior/Rifle (likely mana once skills cost mana). Also need highest attack speed cap (e.g. 400?) since phase 1 goes to level 700.',
    sourceDoc: 'architecture/game-mechanics/hero-stats/README.md'
  },
  {
    kind: 'question', area: 'Skills & Balance', priority: 'high', status: 'new',
    title: 'Simulated balance run: which map, which events, and acceptable class variance?',
    details: 'Decide if the simulated quest/farm run uses Land City or a dedicated test map, how many events a player attends, and whether it runs on live server rules or a standalone simulator.',
    sourceDoc: 'architecture/game-mechanics/balance/README.md'
  },
  {
    kind: 'question', area: 'Leveling & Bosses', priority: 'high', status: 'new',
    title: 'Confirm 400–700 leveling pace (Free: 1 level per 1.5 days?) and daily cap mechanics',
    details: 'User wrote "free is 1.5 per day" — noted as 1 level every 1.5 days so free is slower than Plus (1/day). Confirm exact rule, how daily cap works, and other Plus perks.',
    sourceDoc: 'architecture/game-mechanics/leveling/README.md'
  },
  {
    kind: 'question', area: 'Leveling & Bosses', priority: 'medium', status: 'new',
    title: 'Boss 40s TTK: solo strong player or party, and who gets the reward on PK?',
    details: 'Currently last hit takes XP/drop/quest. Need to decide contribution vs last-hit, revive distance to boss, and scaling when many players hit a boss together.',
    sourceDoc: 'architecture/game-mechanics/bosses/README.md'
  },
  {
    kind: 'question', area: 'Gear & Upgrades', priority: 'medium', status: 'new',
    title: 'Should elite or boss rare items salvage into more than 1 Upgrade Stone?',
    details: 'Currently every rare gives 1 stone (or 500g if bag full), +5% per level, 200g stone sell price, and pity guarantees after X fails. Tune against real drop rates.',
    sourceDoc: 'architecture/game-mechanics/upgrade-gear/README.md'
  },
  {
    kind: 'question', area: 'Story & Art', priority: 'medium', status: 'new',
    title: 'Water Rifle & Water Revolver look too modern for Age 1 (Greece)',
    details: 'Story rule says no modern/automatic guns. Decide whether Water Rifle/Revolver are lore-explained as Atlantis relics or redesigned into slingshot/Greek crossbow.',
    sourceDoc: 'architecture/blueprint/story.md'
  },
  {
    kind: 'question', area: 'Power Rating', priority: 'medium', status: 'new',
    title: 'Player Power display, shop items, and below-recommended penalty',
    details: 'Should shop items ever count toward Power (PvE)? Show Power on HUD always or only in hero window? How strong should the below-recommended Power penalty be?',
    sourceDoc: 'architecture/game-mechanics/player-power-rating/README.md'
  },
  {
    kind: 'question', area: 'Networking & Hosting', priority: 'medium', status: 'new',
    title: 'Optimizations v2 open decisions (decide as each phase is built)',
    details: '3.1: TCP feel on mobile data? 7.1: 400 attack speed cap? 7.2: speed penalty attacking while moving? 8.1: daily boss reward limit & choosing gates? 10.1/10.5: 16-tile fog circle, wall blocking, bosses visible through fog?',
    sourceDoc: 'architecture/optimizations-v2/README.md'
  },
  {
    kind: 'question', area: 'Networking & Hosting', priority: 'low', status: 'new',
    title: 'Hosting provider, region, VPS size & separate pre-launch test server',
    details: 'Pick exact VPS size and EU/target region after running the 300-client load test.',
    sourceDoc: 'architecture/hosting/README.md'
  },

  // ---- TODOS (TO IMPLEMENT) ----
  {
    kind: 'todo', area: 'Skills & Balance', priority: 'high', status: 'new',
    title: 'Testing Progress Map ("Test Sandbox") — 3 Balance Arenas (Daily Sim, 1v1 PvP, PvE Dummy DPS)',
    details: [
      'Special arena map ("Test Sandbox") where predefined heroes with fixed stats/gear/skills run automated or manual balance tests:',
      '• Sandbox 1 — Daily Activity & Progression Sim: Spawns a map\'s monsters at a single spot in scripted order (e.g. 30% mobs, 40% elites/bosses + reset/daily XP & PvP events + 2-hour Boss dropping up to 15 XP pots). Predefined hero enters to measure clear pace, tune boss attack damage per level, and catch imbalanced heroes.',
      '• Sandbox 2 — 1v1 PvP Arena: Heroes at matching progression fight 1v1 (including ranged spacing analysis) to tune spell damage per level. Allows map/situational class strengths while keeping overall balance close.',
      '• Sandbox 3 — PvE DPS Dummy Arena: Infinite-HP doll in two setups — Single Target and 5-Target Pack (splash, Weapon Bounce, AoE, summons) — recording DPS breakdown to buff or nerf classes.'
    ].join('\n'),
    sourceDoc: 'architecture/game-mechanics/balance/README.md'
  },
  {
    kind: 'todo', area: 'Skills & Balance', priority: 'high', status: 'new',
    title: 'Redesign all 4 hero class skill sets & replace flat-5000 Bloody Grenade',
    details: 'Move Bloody Grenade and all new active/passive skills onto rank damage multipliers, centitile cast range & effect radius, and mana costs.',
    sourceDoc: 'architecture/game-mechanics/skills/README.md'
  },
  {
    kind: 'todo', area: 'Hero Stats', priority: 'high', status: 'new',
    title: 'Implement attribute point reset, per-class stat scaling & item.need_agility',
    details: 'Add gold reset for stats, +20 HP/lvl, Rifle STR HP + in-combat regen, class AGI speed scaling, and gear agility checks in ItemService.equip & UI.',
    sourceDoc: 'architecture/game-mechanics/hero-stats/README.md'
  },
  {
    kind: 'todo', area: 'Gear & Upgrades', priority: 'high', status: 'new',
    title: 'Test Upgrade window, +N icons & keeper texts in live Play',
    details: 'Server & Admin UI built and tested (V46); client screens verified in BagShot only — needs full live Play test.',
    sourceDoc: 'architecture/game-mechanics/upgrade-gear/README.md'
  },
  {
    kind: 'todo', area: 'Damage & Combat', priority: 'medium', status: 'new',
    title: 'Add hero magic armor, magic-dealing monsters & Poison/DoT tuning',
    details: 'Heroes currently have one armor stat; monsters have magic_armor = armor. Differentiate physical vs magic defense and tune mob poison/burn/bleed.',
    sourceDoc: 'architecture/game-mechanics/damage-types/README.md'
  },
  {
    kind: 'todo', area: 'Leveling & Bosses', priority: 'medium', status: 'new',
    title: 'Raise MAX_LEVEL to 700, widen MobSpot level (>255) & build 1–700 XP curve',
    details: 'Current MAX_LEVEL is 400, MobSpot uses u8 (max 255), and XP uses flat x1.2 scaling with no daily cap.',
    sourceDoc: 'architecture/game-mechanics/leveling/README.md'
  },
  {
    kind: 'todo', area: 'Leveling & Bosses', priority: 'medium', status: 'new',
    title: 'Implement level-gap damage bonus/penalty on farming spots',
    details: 'Prevent low-level heroes from comfortably farming far higher spots even with buffs, and make last map spots extra large.',
    sourceDoc: 'architecture/game-mechanics/mobs/README.md'
  },
  {
    kind: 'todo', area: 'Events & Endgame', priority: 'medium', status: 'new',
    title: 'Tower Defence Wars',
    details: 'To be discussed.',
    sourceDoc: 'Events tab'
  },
  {
    kind: 'todo', area: 'Social & Guilds', priority: 'high', status: 'new',
    title: 'Guild system & Guild Boss Dungeon Auction',
    details: [
      'Core Guild feature (notes + AI proposal in Guild tab):',
      '- Guild Master activates the Guild Boss Dungeon when it is time.',
      '- Guild members enter the instanced dungeon together and kill bosses.',
      '- Bosses drop random valuable items into a Guild Auction where members can bid and overbid each other.'
    ].join('\n'),
    sourceDoc: 'Guild tab (notes)'
  },
  {
    kind: 'todo', area: 'Events & Endgame', priority: 'high', status: 'new',
    title: 'Arena EXP Event (Devil Square style, 1–3 players)',
    details: [
      'Flat instanced arena map (Devil Square inspired) — enter any time of day:',
      '- Lobby: First player starts a 1:30 countdown; up to 3 players can join the same run. Auto-party is created and all players share EXP.',
      '- Scaling: Mobs spawn around each player based on their level bracket (new tier every 50 levels: more mobs, stronger, more EXP).',
      '- Escalation (10 minutes): Waves get stronger every minute; elites can spawn from the level range; dead players revive inside the arena.',
      '- Finale: At the end of the run, a Boss spawns for each player.'
    ].join('\n'),
    sourceDoc: 'Daily Engagement / Events'
  },
  {
    kind: 'todo', area: 'Economy & Market', priority: 'high', status: 'new',
    title: 'Game economy',
    details: [
      'Core economy loop & market design (notes in Economy tab):',
      '- Valuable secondary coin (e.g. "Blue Diamonds" — possibly paid, exact rules resolved later).',
      '- HP Potions: free to buy in city, but strict carry limit so players must return to city to restock.',
      '- Constant Coin Demand: players always need coins to buy upgrade items, gems, etc. to progress.',
      '- Market & Bidding: players can sell Rare gear only after Level 70 (nothing sellable before Lv 70; buying allowed if listed). Gear is expensive; open bidding with a 2-hour bid expiration timer.',
      '- Farming Triangle: Normal spots = best EXP; Elites = less EXP, more coins; Bosses = items, medium EXP, medium coins.'
    ].join('\n'),
    sourceDoc: 'Economy tab (notes)'
  },
  {
    kind: 'todo', area: 'Gear & Upgrades', priority: 'medium', status: 'new',
    title: 'Set upgrades and rarity: effects and glowing',
    details: [
      'Decided visual hierarchy for +0 to +50 upgrades (Phase 1 to Lv 700) without visual inflation:',
      '1. Set & Rare items are marked specially in the inventory (frame/badge) and when dropped on the ground (special drop beam/marker), keeping 3D armor clean of rarity clutter. Unique items use dark carbon-weave base + multi-color iridescent shift.',
      '2. Upgrades (+0 -> +50) own the in-world map feeling — 1 new visual layer every +10 (6 states = 3 bits/slot):',
      '   - +0..+9: Raw / clean painted gear (Grey +N badge)',
      '   - +10..+19: Polished metal sheen, catches light (Silver +N)',
      '   - +20..+29: Charged Age-themed armor edge rim + weapon swing glint (Ice Blue +N)',
      '   - +30..+39: Animated sliding reflection wave (Violet +N); Full Set (5pc/7pc) syncs the sweep across the whole body',
      '   - +40..+49: Awakened presence — subtle weapon/shoulder sparks + town rune ring (Gold +N, culled >40m)',
      '   - +50 (Max): Apex / Broken Clock prestige — orbiting clockwork/prismatic sparks + apex weapon trail + nameplate crest (Prismatic +N)',
      '3. Upgrade breakthroughs (+10/+20/+30/+40/+50) play a hammer chime + flash in the 3D bag hero preview.'
    ].join('\n'),
    sourceDoc: 'architecture/game-mechanics/upgrade-gear/README.md'
  },
  {
    kind: 'todo', area: 'Gear & Upgrades', priority: 'medium', status: 'new',
    title: 'Add +5/+9/+12/+15 upgrade glow steps & auto-salvage spare rares option',
    details: 'Send 2 bits per worn slot in Actor/Vitals for upgrade glow; add opt-in "salvage spare rares" toggle to Auto Farming.',
    sourceDoc: 'architecture/game-mechanics/upgrade-gear/README.md'
  },
  {
    kind: 'todo', area: 'Gear & Upgrades', priority: 'medium', status: 'new',
    title: 'Design Grade 2+ gear (Deep Water set & age sets) and potion effects',
    details: 'Each new grade ~x2.5–3 base stats with level/agility gate so next-grade white beats previous-grade rare. Potions currently have no icon or effect.',
    sourceDoc: 'architecture/game-mechanics/items/README.md'
  },
  {
    kind: 'todo', area: 'Client & Models', priority: 'medium', status: 'new',
    title: 'Set LOD screen-size thresholds (0.5 / 0.25), cull distance & test 40-hero crowd on Android',
    details: 'Measure 30 FPS target on slow test phone; add gunshot VFX for the 6 gunmen mobs; build Minimap Fog of War (RT_Fog).',
    sourceDoc: 'CLAUDE.md'
  },
  {
    kind: 'todo', area: 'Power Rating', priority: 'low', status: 'new',
    title: 'Implement Player Power rating (Phase 1: formula, DB column, Vitals, HUD)',
    details: 'PowerFormula k × √(offense × defense), recalc on change only, verify against training dummy kill times.',
    sourceDoc: 'architecture/game-mechanics/player-power-rating/README.md'
  },
  {
    kind: 'todo', area: 'Networking & Hosting', priority: 'high', status: 'new',
    title: 'Start Optimizations v2 Phase 1–3 (Measure, DB batching, TCP-only + TLS, drop UDP)',
    details: 'Server currently runs unencrypted on 127.0.0.1 with UDP + TCP fallback. Add counters, run 50/200 bot load test, test TCP on mobile data, then remove UDP.',
    sourceDoc: 'architecture/optimizations-v2/README.md'
  },
  {
    kind: 'todo', area: 'Networking & Hosting', priority: 'high', status: 'new',
    title: 'Add authentication to Admin UI & build Event Log export/anti-cheat SQL reports',
    details: 'Admin UI has no login (localhost only). Event Log needs fraud kinds (snapBudget, refused moves/attacks, login failures) and 90-day cleanup job.',
    sourceDoc: 'architecture/events-log/README.md'
  },

  // ---- OPEN BUGS ----
  {
    kind: 'bug', area: 'Client & Models', priority: 'medium', status: 'new',
    title: 'Confirm fix for move-loop bug (tile edge clamp, hero switch & mob chase)',
    details: 'Fixed in code (ServerLink::Follow using NextX/NextY, clamping -128..127, FightInput range from NextX/NextY) — waiting for player confirmation in live Play.',
    sourceDoc: 'bugs/move-loop/README.md'
  }
];

const HEROES = [
  {
    name: 'Warrior',
    heroClass: 'WARRIOR',
    primaryAttribute: 'STR',
    description: 'Front-line melee physical fighter (reach 2 tiles). Starts in Land City. Can equip Sword + Shield (rare shield adds +3% total armor) or Dual Swords (full damage on both + set piece). Passive class skill: Weapon Bounce (throws weapon copy to nearby mobs on hit). Planned STR: +1 dmg, +4 HP.'
  },
  {
    name: 'Rifle',
    heroClass: 'RIFLE',
    primaryAttribute: 'AGI',
    description: 'Ranged physical marksman (reach 7 tiles). Starts in Poseidonia (Water City 1). Offhand Water Revolver fires automatically every 2.5 rifle intervals for 2x damage roll. Active skill: Bloody Grenade (to be redesigned). Planned choice: full AGI damage vs. STR (+10 HP & +0.1 HP/s in-combat regen).'
  },
  {
    name: 'Mage',
    heroClass: 'MAGE',
    primaryAttribute: 'ENE',
    description: 'Ranged magic AoE caster (reach 4 tiles). Starts in Poseidonia (Water City 1). Wields Staff + Shield (rare shield adds +3% total armor). Active skill: Riptide Nova (water burst AoE, to be redesigned). Damage scales with Energy and hits monster Magic Armor.'
  },
  {
    name: 'Medic',
    heroClass: 'MEDIC',
    primaryAttribute: 'ENE',
    description: 'Time-travelling ranged magic support & summoner from the future. Starts in Land City. Weapon beam (reach 6) bounces up to 3 tiles to heal most-hurt ally for 40% of damage. Offhand Water Drone shoots every 2.2s (35% roll) and summons a Skeleton Archer (60% HP, shoots every 2.8s for 90% roll). Active skill: Drone Ripple.'
  }
];

const ITEMS = [
  // Warrior Water Set (G1)
  { hero: 'Warrior', name: 'Water Sword (G1)', dmgMin: 15, dmgMax: 15, options: 'Slot: WEAPON or OFFHAND (Dual Wield)\nSize: 1x3\nRare: x1.5 dmg\nUpgrade: +5% base/lvl up to +15\nSet: Water Set (2pc +30% .. 7pc +60%)', description: 'Grade 1 Warrior weapon. Can be worn in Weapon 1 and/or Weapon 2.' },
  { hero: 'Warrior', name: 'Water Shield — Warrior (G1)', dmgMin: 0, dmgMax: 0, options: 'Slot: OFFHAND\nArmor: +8\nSize: 2x2\nRare: x1.5 armor + 3% total armor\nUpgrade: Armor Upgrade Stone (+15 cap)', description: 'Grade 1 Warrior offhand shield.' },
  { hero: 'Warrior', name: 'Water Helm — Warrior (G1)', dmgMin: 0, dmgMax: 0, options: 'Slot: HELM\nArmor: +6\nSize: 2x2\nRare: x1.5 armor\nUpgrade: +5%/lvl up to +15', description: 'Grade 1 Warrior helm (item 311).' },
  { hero: 'Warrior', name: 'Water Armor — Warrior (G1)', dmgMin: 0, dmgMax: 0, options: 'Slot: ARMOR\nArmor: +10\nSize: 2x2\nRare: x1.5 armor\nUpgrade: +5%/lvl up to +15', description: 'Grade 1 Warrior chest armor.' },
  { hero: 'Warrior', name: 'Water Pants — Warrior (G1)', dmgMin: 0, dmgMax: 0, options: 'Slot: PANTS\nArmor: +8\nSize: 2x2\nRare: x1.5 armor', description: 'Grade 1 Warrior pants.' },
  { hero: 'Warrior', name: 'Water Gloves — Warrior (G1)', dmgMin: 0, dmgMax: 0, options: 'Slot: GLOVES\nArmor: +4\nSize: 2x2\nRare: x1.5 armor', description: 'Grade 1 Warrior gloves.' },
  { hero: 'Warrior', name: 'Water Boots — Warrior (G1)', dmgMin: 0, dmgMax: 0, options: 'Slot: BOOTS\nArmor: +4\nSize: 2x2\nRare: x1.5 armor', description: 'Grade 1 Warrior boots.' },
  // Rifle Water Set (G1)
  { hero: 'Rifle', name: 'Water Rifle (G1)', dmgMin: 15, dmgMax: 15, options: 'Slot: WEAPON\nRange: 7 tiles\nSize: 1x3\nRare: x1.5 dmg\nUpgrade: Weapon Upgrade Stone (+15 cap)', description: 'Grade 1 Rifle primary weapon.' },
  { hero: 'Rifle', name: 'Water Revolver (G1)', dmgMin: 5, dmgMax: 5, options: 'Slot: OFFHAND (item 171)\nSize: 1x2\nAuto-fires 2x dmg roll every 2.5 rifle intervals (half turn)\nUpgrade: Weapon Upgrade Stone', description: 'Worn in belt holster; fires automatically between rifle shots.' },
  { hero: 'Rifle', name: 'Water Armor Set — Rifle (G1)', dmgMin: 0, dmgMax: 0, options: 'Helm +6, Armor +10, Pants +8, Gloves +4, Boots +4 (Total +32 base armor)\nSet bonus: 2pc +30% .. 7pc +60%', description: 'Grade 1 Rifle armor pieces (HQ models with hand-made LOD2).' },
  // Mage Water Set (G1)
  { hero: 'Mage', name: 'Water Staff (G1)', dmgMin: 15, dmgMax: 15, options: 'Slot: WEAPON\nDamage Type: Magic\nRange: 4 tiles\nSize: 1x3\nRare: x1.5 dmg', description: 'Grade 1 Mage staff.' },
  { hero: 'Mage', name: 'Water Shield — Mage (G1)', dmgMin: 0, dmgMax: 0, options: 'Slot: OFFHAND\nArmor: +8\nSize: 2x2\nRare: x1.5 armor + 3% total armor', description: 'Grade 1 Mage offhand shield.' },
  { hero: 'Mage', name: 'Water Armor Set — Mage (G1)', dmgMin: 0, dmgMax: 0, options: 'Helm +6, Armor +10, Pants +8, Gloves +4, Boots +4 (Total +32 base armor)\nSet bonus: 2pc +30% .. 7pc +60%', description: 'Grade 1 Mage armor pieces.' },
  // Medic Water Set (G1)
  { hero: 'Medic', name: 'Water Relic / Beam (G1)', dmgMin: 15, dmgMax: 15, options: 'Slot: WEAPON\nDamage Type: Magic\nRange: 6 tiles\nBeam bounces 3 tiles to heal most-hurt ally for 40% dmg', description: 'Grade 1 Medic weapon with healing bounce beam.' },
  { hero: 'Medic', name: 'Water Drone (G1)', dmgMin: 0, dmgMax: 0, options: 'Slot: OFFHAND (item 471)\nShoots every 2.2s (35% roll, range 7); own hit 60%\nSummons Skeleton Archer (60% HP, 10 armor, 2.8s, 90% roll, 30s respawn)\nUpgrade: +5% drone shot/lvl', description: 'Medic future-tech offhand drone & Skeleton Archer summoner.' },
  { hero: 'Medic', name: 'Water Armor Set — Medic (G1)', dmgMin: 0, dmgMax: 0, options: 'Helm +6, Armor +10, Pants +8, Gloves +4, Boots +4 (Total +32 base armor)\nSet bonus: 2pc +30% .. 7pc +60%', description: 'Grade 1 Medic armor pieces.' },
  // Shared Consumables & Upgrade Materials
  { hero: null, name: 'Weapon Upgrade Stone', dmgMin: 0, dmgMax: 0, options: 'Item ID: 991 | Slot: UPGRADE | 1x1 Stackable | Tradable\nSource: Salvage rare weapon/revolver/drone (1 stone) or mob drop (30/day cap)\nSell to keeper: 200g (never sold by keeper)', description: 'Upgrades weapons, Water Revolver, and Attack Drone (+5% base/lvl, safe every +3).' },
  { hero: null, name: 'Armor Upgrade Stone', dmgMin: 0, dmgMax: 0, options: 'Item ID: 992 | Slot: UPGRADE | 1x1 Stackable | Tradable\nSource: Salvage rare helm/armor/gloves/pants/boots/shield (1 stone) or mob drop (30/day cap)\nSell to keeper: 200g', description: 'Upgrades armor pieces and shields (+5% base/lvl, safe every +3).' },
  { hero: null, name: 'Health & Mana Potions', dmgMin: 0, dmgMax: 0, options: 'Slot: POTION (IDs 981+) | 1x1 Stackable | Any class\nStatus: In DB, effects & icons not yet built', description: 'Consumable recovery potions (planned).' }
];

const SKILLS = [
  { hero: 'Rifle', name: 'Bloody Grenade [v0 Baseline]', description: 'ID 0 | ACTIVE | CD: 3s (10s in V14) | Mult: 3.00x (+10%/rank) | Cast Range: 648 | Radius: 245. Currently deals flat 5000 test damage ignoring armor — scheduled for full redesign.' },
  { hero: 'Rifle', name: 'Water Revolver Auto-Shot [Offhand]', description: 'PASSIVE/OFFHAND | Fires automatically every 2.5 rifle intervals between normal shots (takes half a turn) for 200% of hero damage roll.' },
  { hero: 'Warrior', name: 'Weapon Bounce [v0 Baseline]', description: 'ID 4 | PASSIVE | Bounces = Rank (1..5), 40% of normal hit per bounce, radius 347 (3 tiles), 280 ms/leg. Only triggers on landing normal hits; each mob hit once per throw. Inspired by Diablo Immortal Spinning Shield / Chakram.' },
  { hero: 'Warrior', name: 'Dual Wield / Shield Stance [Offhand]', description: 'PASSIVE/OFFHAND | Wearing 2 swords grants full damage from both + counts as set piece. Wearing a rare shield grants +3% total armor.' },
  { hero: 'Mage', name: 'Riptide Nova [v0 Baseline]', description: 'ID 1 | ACTIVE | CD: 3s | Mult: 4.00x (+10%/rank) | Cast Range: 448 | Radius: 367. Ring of water bursts among monsters — scheduled for full skill set redesign.' },
  { hero: 'Medic', name: 'Drone Ripple [v0 Baseline]', description: 'ID 2 | ACTIVE | CD: 3s | Mult: 3.00x (+10%/rank) | Cast Range: 448 | Radius: 367. Drone sends out a ripple that hurts monsters and heals allies — scheduled for full skill set redesign.' },
  { hero: 'Medic', name: 'Healing Bounce Beam [Weapon]', description: 'BASIC ATTACK | Range 6 tiles. Magic beam hits target and jumps up to 3 tiles to the most-hurt ally (Skeleton Archer or other hero, not self), healing 40% of damage dealt.' },
  { hero: 'Medic', name: 'Attack Drone & Skeleton Archer [Offhand]', description: 'SUMMON/OFFHAND | Independent clocks: Drone fires every 2.2s (35% roll, range 7); Skeleton Archer has 60% hero HP, 10 armor, fires every 2.8s (90% roll, range 6), 30s respawn.' }
];

const TYPES = [
  { group: 'Damage Types', name: 'Physical', description: 'Warrior (STR) & Rifle (AGI). Reduced by target Armor: roll × 100 / (100 + armor).' },
  { group: 'Damage Types', name: 'Magic', description: 'Mage (ENE) & Medic including Drone/Archer (ENE). Reduced by target Magic Armor.' },
  { group: 'Damage Types', name: 'Double', description: 'x2 normal damage (#38F2FF Ice Blue). Starts at 0%; sources TBD.' },
  { group: 'Damage Types', name: 'True Strike', description: 'Effect TBD (#F4F8FF Silver White). Starts at 0%; mutually exclusive with Double/Fatal on one hit.' },
  { group: 'Damage Types', name: 'Fatal', description: 'x3 normal damage (#FF3B30 Orange-Red with gold edge). Starts at 0%; sources TBD.' },
  { group: 'Damage Types', name: 'Poison', description: 'Small damage ticks over time (#7CFF3B Venom Green). Used by monster spells (burns/wounds too).' },
  { group: 'Damage Types', name: 'Pure (PvP Only)', description: 'Ignores all armor & reductions (#E056FD Violet in brackets ‹N›). Shown beside normal hit on heroes only; never triggers Double/Fatal.' },
  { group: 'Debuffs (V51)', name: 'Poison / Burn / Bleed', description: 'Damage over time each second from mob spells. Cleared by safe zone, death, or map change.' },
  { group: 'Debuffs (V51)', name: 'Stun / Root', description: 'Hard CC from mob spells. Grants 5-second immunity to another stun or root afterwards.' },
  { group: 'Debuffs (V51)', name: 'Slow / Sunder', description: 'Reduces movement speed (Slow) or reduces armor (Sunder).' },
  { group: 'Mob Tiers', name: 'Tier 0 — Normal Mob', description: 'Camps of 11 (2s respawn), max 3 aggro per hero. Best XP/h, 3% white G1 drop, 1/200 upgrade stone.' },
  { group: 'Mob Tiers', name: 'Tier 1 — Elite', description: 'Target 40–50s kill. 20% rare G1 drop, 1/5 upgrade stone, 2 mob spells, ~30% of boss loot pool.' },
  { group: 'Mob Tiers', name: 'Tier 2 — Boss', description: 'Target ~40s for strong players (PK contest). 50% rare G1 drop, 100% upgrade stone, 3 spells (3rd below 50% HP).' },
  { group: 'Gear Grades & Rarity', name: 'Grade 0 (Base Leather)', description: 'Always worn under gear; never an item instance; never shown in bag or hero panel.' },
  { group: 'Gear Grades & Rarity', name: 'Grade 1 — White / Rare', description: 'Water Set. White = 100% base; Rare = 150% base + sliding water glow. Set bonus +30% (2pc) to +60% (7pc). Upgrades up to +15.' },
  { group: 'Gear Grades & Rarity', name: 'Grade 2+ (Planned)', description: 'Each grade ~x2.5–3 base stats, +15 higher upgrade cap (+30 for G2), level & agility requirements (e.g. Deep Water Set for Lv 500–600).' }
];

const PVP_MODES = [
  { name: 'Open World Boss PK (Planned)', whoCanAttack: 'Players contesting world bosses outside safe zones', description: 'Bosses take ~40s to kill so a killed player can revive and return to contest. Pure damage applies alongside normal damage in PvP.', source: 'architecture/game-mechanics/bosses/README.md' },
  { name: 'Arena / Small-Team PvP (Planned)', whoCanAttack: 'Matched teams / solo players', description: 'Short fair matches using Elo/Glicko skill rating within wide Power brackets (widening while waiting). Paid items never boost PvP Power; optional GW2-style stat normalization.', source: 'architecture/game-mechanics/player-power-rating/README.md' },
  { name: 'Guild vs Guild Battle (Planned)', whoCanAttack: 'Opposing guilds in timed objective zone', description: '40–50+ player real-time clash — primary stress test for server crowd networking.', source: 'architecture/blueprint/blueprint.md' }
];

const STAT_PROGRESS = [
  // Planned hero stats milestones from architecture/game-mechanics/hero-stats/README.md
  { cls: 'Warrior (75% STR / 25% AGI)', level: 1, stat: 'Agility Needed (Gear)', val: 50 },
  { cls: 'Warrior (75% STR / 25% AGI)', level: 50, stat: 'Agility Needed (Gear)', val: 111 },
  { cls: 'Warrior (75% STR / 25% AGI)', level: 100, stat: 'Agility Needed (Gear)', val: 174 },
  { cls: 'Warrior (75% STR / 25% AGI)', level: 100, stat: 'Attack Speed', val: 125 },
  { cls: 'Warrior (75% STR / 25% AGI)', level: 100, stat: 'DPS (White G1)', val: 339 },
  { cls: 'Warrior (75% STR / 25% AGI)', level: 100, stat: 'Health', val: 4965 },
  { cls: 'Warrior (75% STR / 25% AGI)', level: 200, stat: 'Agility Needed (Gear)', val: 299 },
  { cls: 'Warrior (75% STR / 25% AGI)', level: 400, stat: 'Agility Needed (Gear)', val: 549 },
  { cls: 'Warrior (75% STR / 25% AGI)', level: 400, stat: 'Attack Speed', val: 200 },
  { cls: 'Warrior (75% STR / 25% AGI)', level: 400, stat: 'DPS (White G1)', val: 1948 },
  { cls: 'Warrior (75% STR / 25% AGI)', level: 400, stat: 'Health', val: 15465 },
  { cls: 'Rifle (Full AGI)', level: 1, stat: 'Agility Needed (Gear)', val: 70 },
  { cls: 'Rifle (Full AGI)', level: 50, stat: 'Agility Needed (Gear)', val: 193 },
  { cls: 'Rifle (Full AGI)', level: 100, stat: 'Agility Needed (Gear)', val: 318 },
  { cls: 'Rifle (Full AGI)', level: 100, stat: 'Attack Speed', val: 112 },
  { cls: 'Rifle (Full AGI)', level: 100, stat: 'DPS (White G1)', val: 393 },
  { cls: 'Rifle (Full AGI)', level: 100, stat: 'Health', val: 3480 },
  { cls: 'Rifle (Full AGI)', level: 200, stat: 'Agility Needed (Gear)', val: 568 },
  { cls: 'Rifle (Full AGI)', level: 400, stat: 'Agility Needed (Gear)', val: 1068 },
  { cls: 'Rifle (Full AGI)', level: 400, stat: 'Attack Speed', val: 150 },
  { cls: 'Rifle (Full AGI)', level: 400, stat: 'DPS (White G1)', val: 1929 },
  { cls: 'Rifle (Full AGI)', level: 400, stat: 'Health', val: 9480 },
  { cls: 'Rifle (Balanced 75/25)', level: 100, stat: 'Attack Speed', val: 109 },
  { cls: 'Rifle (Balanced 75/25)', level: 100, stat: 'DPS (White G1)', val: 297 },
  { cls: 'Rifle (Balanced 75/25)', level: 100, stat: 'Health', val: 4718 },
  { cls: 'Rifle (Balanced 75/25)', level: 100, stat: 'In-Combat Regen / s', val: 12 },
  { cls: 'Rifle (Balanced 75/25)', level: 400, stat: 'Attack Speed', val: 137 },
  { cls: 'Rifle (Balanced 75/25)', level: 400, stat: 'DPS (White G1)', val: 1340 },
  { cls: 'Rifle (Balanced 75/25)', level: 400, stat: 'Health', val: 14468 },
  { cls: 'Rifle (Balanced 75/25)', level: 400, stat: 'In-Combat Regen / s', val: 50 },
  { cls: 'Mage / Medic (75% ENE / 25% AGI)', level: 100, stat: 'Attack Speed', val: 125 },
  { cls: 'Mage / Medic (75% ENE / 25% AGI)', level: 100, stat: 'DPS (White G1)', val: 339 },
  { cls: 'Mage / Medic (75% ENE / 25% AGI)', level: 100, stat: 'Health', val: 3480 },
  { cls: 'Mage / Medic (75% ENE / 25% AGI)', level: 400, stat: 'Attack Speed', val: 200 },
  { cls: 'Mage / Medic (75% ENE / 25% AGI)', level: 400, stat: 'DPS (White G1)', val: 1948 },
  { cls: 'Mage / Medic (75% ENE / 25% AGI)', level: 400, stat: 'Health', val: 9480 }
];

// V40 placeholder 3-branch × 8-spot skill trees for all 4 classes
const SPOT_XY = {
  1: [0, 0],
  2: [-110, 120],
  3: [110, 120],
  4: [0, 220],
  5: [110, 340],
  6: [-110, 340],
  7: [-40, 460],
  8: [90, 560]
};

const TALENT_TREES = {
  RIFLE: [
    // Branch 1: POWDER & SHELL
    { b: 1, s: 1, id: 'R1_1', name: 'Bloody Grenade', desc: 'Throws a grenade that bursts among monsters (Starting Active).', type: 'starting', mods: ['Active Skill (ID 0)'], p: [] },
    { b: 1, s: 2, id: 'R1_2', name: 'Wide Burst', desc: 'More powder in every shell.', type: 'normal', mods: ['Skill area +3..15%'], p: ['R1_1'] },
    { b: 1, s: 3, id: 'R1_3', name: 'Black Powder', desc: 'A hotter charge for the grenade.', type: 'normal', mods: ['Skill damage +3..15%'], p: ['R1_1'] },
    { b: 1, s: 4, id: 'R1_4', name: 'Quick Fuse', desc: 'The next grenade is ready sooner.', type: 'normal', mods: ['Skill cooldown -2..10%'], p: ['R1_1', 'R1_2'] },
    { b: 1, s: 5, id: 'R1_5', name: 'Shrapnel', desc: 'Splinters of brass and coral. (4 pts)', type: 'notable', mods: ['Skill damage +6..18%'], p: ['R1_3', 'R1_4'] },
    { b: 1, s: 6, id: 'R1_6', name: 'Shock Wave', desc: 'The blast rolls on like a wave. (4 pts)', type: 'notable', mods: ['Skill area +6..18%'], p: ['R1_2'] },
    { b: 1, s: 7, id: 'R1_7', name: 'Salvage', desc: 'Finds coins in what is left. (8 pts)', type: 'notable', mods: ['Gold +8..24%'], p: ['R1_4', 'R1_6'] },
    { b: 1, s: 8, id: 'R1_8', name: 'Depth Charge', desc: 'The heaviest charge the sea has seen. (12 pts)', type: 'keystone', mods: ['Skill damage +15%'], p: ['R1_5'] },
    // Branch 2: DEADEYE
    { b: 2, s: 1, id: 'R2_1', name: 'Steady Aim', desc: 'A calm hand and a clear eye.', type: 'starting', mods: ['Hit chance +1..5%'], p: [] },
    { b: 2, s: 2, id: 'R2_2', name: 'Sharp Shot', desc: 'Every shot goes where it hurts.', type: 'normal', mods: ['Weapon damage +2..10%'], p: ['R2_1'] },
    { b: 2, s: 3, id: 'R2_3', name: 'Fast Hands', desc: 'Reloads without looking.', type: 'normal', mods: ['Attack speed +1..5'], p: ['R2_1'] },
    { b: 2, s: 4, id: 'R2_4', name: 'Weak Spot', desc: 'Knows where the armor ends.', type: 'normal', mods: ['Crit chance +1..5%'], p: ['R2_1', 'R2_2'] },
    { b: 2, s: 5, id: 'R2_5', name: 'Hawk Eye', desc: 'Nothing hides from these goggles. (4 pts)', type: 'notable', mods: ['Hit chance +2..6%'], p: ['R2_3', 'R2_4'] },
    { b: 2, s: 6, id: 'R2_6', name: 'Rapid Fire', desc: 'The barrel never cools. (4 pts)', type: 'notable', mods: ['Attack speed +2..6'], p: ['R2_2'] },
    { b: 2, s: 7, id: 'R2_7', name: 'Marksman', desc: 'Master of the long barrel. (8 pts)', type: 'notable', mods: ['Weapon damage +4..12%'], p: ['R2_4', 'R2_6'] },
    { b: 2, s: 8, id: 'R2_8', name: 'Bullseye', desc: 'One shot, one splash. (12 pts)', type: 'keystone', mods: ['Crit chance +5%'], p: ['R2_5'] },
    // Branch 3: SEA RANGER
    { b: 3, s: 1, id: 'R3_1', name: 'Tough Hide', desc: 'Years of salt and wind.', type: 'starting', mods: ['Health +1..5%'], p: [] },
    { b: 3, s: 2, id: 'R3_2', name: 'Brass Plates', desc: 'Extra plates under the coat.', type: 'normal', mods: ['Armor +2..10%'], p: ['R3_1'] },
    { b: 3, s: 3, id: 'R3_3', name: 'Second Wind', desc: 'A won fight gives new strength.', type: 'normal', mods: ['Kill heal +1..5%'], p: ['R3_1'] },
    { b: 3, s: 4, id: 'R3_4', name: 'Treasure Nose', desc: 'Smells gold under water.', type: 'normal', mods: ['Gold +4..20%'], p: ['R3_1', 'R3_2'] },
    { b: 3, s: 5, id: 'R3_5', name: 'Sea Legs', desc: 'Rolls with every blow. (4 pts)', type: 'notable', mods: ['Guard +2..6%'], p: ['R3_3', 'R3_4'] },
    { b: 3, s: 6, id: 'R3_6', name: 'Old Sailor', desc: 'Not even the kraken sank him. (4 pts)', type: 'notable', mods: ['Health +2..6%'], p: ['R3_2'] },
    { b: 3, s: 7, id: 'R3_7', name: 'Diving Armor', desc: 'Made for the deep. (8 pts)', type: 'notable', mods: ['Armor +4..12%'], p: ['R3_4', 'R3_6'] },
    { b: 3, s: 8, id: 'R3_8', name: 'Unsinkable', desc: 'He always comes back up. (12 pts)', type: 'keystone', mods: ['Guard +5%'], p: ['R3_5'] }
  ],
  WARRIOR: [
    { b: 1, s: 1, id: 'W1_1', name: 'Weapon Bounce', desc: 'Hits send weapon copy bouncing to more mobs (Starting Passive).', type: 'starting', mods: ['Passive Skill (ID 4)'], p: [] },
    { b: 1, s: 2, id: 'W1_2', name: 'Long Throw', desc: 'The weapon flies further.', type: 'normal', mods: ['Skill area +3..15%'], p: ['W1_1'] },
    { b: 1, s: 3, id: 'W1_3', name: 'Heavy Throw', desc: 'It lands with all his weight.', type: 'normal', mods: ['Skill damage +3..15%'], p: ['W1_1'] },
    { b: 1, s: 4, id: 'W1_4', name: 'Sharp Edge', desc: 'Ground on coral every morning.', type: 'normal', mods: ['Weapon damage +2..10%'], p: ['W1_1', 'W1_2'] },
    { b: 1, s: 5, id: 'W1_5', name: 'Returning Tide', desc: 'Comes back faster than it left. (4 pts)', type: 'notable', mods: ['Skill damage +6..18%'], p: ['W1_3', 'W1_4'] },
    { b: 1, s: 6, id: 'W1_6', name: 'Far Shore', desc: 'No monster is too far. (4 pts)', type: 'notable', mods: ['Skill area +6..18%'], p: ['W1_2'] },
    { b: 1, s: 7, id: 'W1_7', name: 'Blade Dance', desc: 'One move flows into the next. (8 pts)', type: 'notable', mods: ['Attack speed +2..6'], p: ['W1_4', 'W1_6'] },
    { b: 1, s: 8, id: 'W1_8', name: 'Storm of Steel', desc: 'The weapon becomes a storm. (12 pts)', type: 'keystone', mods: ['Skill damage +15%'], p: ['W1_5'] },
    { b: 2, s: 1, id: 'W2_1', name: 'Battle Cry', desc: 'Heard on every shore.', type: 'starting', mods: ['Weapon damage +2..10%'], p: [] },
    { b: 2, s: 2, id: 'W2_2', name: 'Wild Swing', desc: 'No time to think.', type: 'normal', mods: ['Attack speed +1..5'], p: ['W2_1'] },
    { b: 2, s: 3, id: 'W2_3', name: 'Sure Strike', desc: 'The blade finds its way.', type: 'normal', mods: ['Hit chance +1..5%'], p: ['W2_1'] },
    { b: 2, s: 4, id: 'W2_4', name: 'Fury', desc: 'Anger like a storm tide.', type: 'normal', mods: ['Crit chance +1..5%'], p: ['W2_1', 'W2_2'] },
    { b: 2, s: 5, id: 'W2_5', name: 'Shark Bite', desc: 'Bites and does not let go. (4 pts)', type: 'notable', mods: ['Weapon damage +4..12%'], p: ['W2_3', 'W2_4'] },
    { b: 2, s: 6, id: 'W2_6', name: 'Frenzy', desc: 'Blood in the water. (4 pts)', type: 'notable', mods: ['Attack speed +2..6'], p: ['W2_2'] },
    { b: 2, s: 7, id: 'W2_7', name: 'Kraken Grip', desc: 'What he grabs stays grabbed. (8 pts)', type: 'notable', mods: ['Hit chance +2..6%'], p: ['W2_4', 'W2_6'] },
    { b: 2, s: 8, id: 'W2_8', name: 'Wrath of the Sea', desc: 'The sea itself strikes. (12 pts)', type: 'keystone', mods: ['Crit chance +5%'], p: ['W2_5'] },
    { b: 3, s: 1, id: 'W3_1', name: 'Thick Skin', desc: 'It takes more than teeth.', type: 'starting', mods: ['Health +1..5%'], p: [] },
    { b: 3, s: 2, id: 'W3_2', name: 'Bronze Guard', desc: 'Old bronze, still good.', type: 'normal', mods: ['Armor +2..10%'], p: ['W3_1'] },
    { b: 3, s: 3, id: 'W3_3', name: 'Victory', desc: 'Winning is the best medicine.', type: 'normal', mods: ['Kill heal +1..5%'], p: ['W3_1'] },
    { b: 3, s: 4, id: 'W3_4', name: 'Shield Wall', desc: 'Stands like a wall.', type: 'normal', mods: ['Guard +1..5%'], p: ['W3_1', 'W3_2'] },
    { b: 3, s: 5, id: 'W3_5', name: 'War Loot', desc: 'To the winner the gold. (4 pts)', type: 'notable', mods: ['Gold +8..24%'], p: ['W3_3', 'W3_4'] },
    { b: 3, s: 6, id: 'W3_6', name: 'Giant Heart', desc: 'A heart as big as a drum. (4 pts)', type: 'notable', mods: ['Health +2..6%'], p: ['W3_2'] },
    { b: 3, s: 7, id: 'W3_7', name: 'Coral Armor', desc: 'Coral grows over the plates. (8 pts)', type: 'notable', mods: ['Armor +4..12%'], p: ['W3_4', 'W3_6'] },
    { b: 3, s: 8, id: 'W3_8', name: 'Sea Fortress', desc: 'The waves break on him. (12 pts)', type: 'keystone', mods: ['Guard +5%'], p: ['W3_5'] }
  ],
  MAGE: [
    { b: 1, s: 1, id: 'M1_1', name: 'Riptide Nova', desc: 'A ring of water bursts out among monsters (Starting Active).', type: 'starting', mods: ['Active Skill (ID 1)'], p: [] },
    { b: 1, s: 2, id: 'M1_2', name: 'Wide Tide', desc: 'The tide reaches further.', type: 'normal', mods: ['Skill area +3..15%'], p: ['M1_1'] },
    { b: 1, s: 3, id: 'M1_3', name: 'Undertow', desc: 'The water pulls with more force.', type: 'normal', mods: ['Skill damage +3..15%'], p: ['M1_1'] },
    { b: 1, s: 4, id: 'M1_4', name: 'Flowing Mind', desc: 'The next spell comes sooner.', type: 'normal', mods: ['Skill cooldown -2..10%'], p: ['M1_1', 'M1_2'] },
    { b: 1, s: 5, id: 'M1_5', name: 'Crushing Wave', desc: 'The weight of the whole sea. (4 pts)', type: 'notable', mods: ['Skill damage +6..18%'], p: ['M1_3', 'M1_4'] },
    { b: 1, s: 6, id: 'M1_6', name: 'Open Sea', desc: 'No shore can hold it. (4 pts)', type: 'notable', mods: ['Skill area +6..18%'], p: ['M1_2'] },
    { b: 1, s: 7, id: 'M1_7', name: 'Ebb and Flow', desc: 'Spell follows spell. (8 pts)', type: 'notable', mods: ['Skill cooldown -4..12%'], p: ['M1_4', 'M1_6'] },
    { b: 1, s: 8, id: 'M1_8', name: 'Tsunami', desc: 'The last wave is the highest. (12 pts)', type: 'keystone', mods: ['Skill damage +15%'], p: ['M1_5'] },
    { b: 2, s: 1, id: 'M2_1', name: 'Coral Staff', desc: 'The staff remembers the reef.', type: 'starting', mods: ['Weapon damage +2..10%'], p: [] },
    { b: 2, s: 2, id: 'M2_2', name: 'Clear Sight', desc: 'Sees through troubled water.', type: 'normal', mods: ['Hit chance +1..5%'], p: ['M2_1'] },
    { b: 2, s: 3, id: 'M2_3', name: 'Swift Current', desc: 'Casts as fast as a stream.', type: 'normal', mods: ['Attack speed +1..5'], p: ['M2_1'] },
    { b: 2, s: 4, id: 'M2_4', name: 'Sharp Coral', desc: 'Edges that cut deep.', type: 'normal', mods: ['Crit chance +1..5%'], p: ['M2_1', 'M2_2'] },
    { b: 2, s: 5, id: 'M2_5', name: 'Pearl Focus', desc: 'A pearl gathers the light. (4 pts)', type: 'notable', mods: ['Weapon damage +4..12%'], p: ['M2_3', 'M2_4'] },
    { b: 2, s: 6, id: 'M2_6', name: 'Rushing Stream', desc: 'The stream becomes a river. (4 pts)', type: 'notable', mods: ['Attack speed +2..6'], p: ['M2_2'] },
    { b: 2, s: 7, id: 'M2_7', name: 'Deep Focus', desc: 'One thought, one target. (8 pts)', type: 'notable', mods: ['Hit chance +2..6%'], p: ['M2_4', 'M2_6'] },
    { b: 2, s: 8, id: 'M2_8', name: 'Heart of the Reef', desc: 'The reef strikes with her. (12 pts)', type: 'keystone', mods: ['Crit chance +5%'], p: ['M2_5'] },
    { b: 3, s: 1, id: 'M3_1', name: 'Water Shell', desc: 'A thin shell of hard water.', type: 'starting', mods: ['Armor +2..10%'], p: [] },
    { b: 3, s: 2, id: 'M3_2', name: 'Life Spring', desc: 'A spring that never dries.', type: 'normal', mods: ['Health +1..5%'], p: ['M3_1'] },
    { b: 3, s: 3, id: 'M3_3', name: 'Soul Tide', desc: 'The tide brings strength back.', type: 'normal', mods: ['Kill heal +1..5%'], p: ['M3_1'] },
    { b: 3, s: 4, id: 'M3_4', name: 'Mist Veil', desc: 'Blows get lost in the mist.', type: 'normal', mods: ['Guard +1..5%'], p: ['M3_1', 'M3_2'] },
    { b: 3, s: 5, id: 'M3_5', name: 'Pearl Hunter', desc: 'Pearls sell well. (4 pts)', type: 'notable', mods: ['Gold +8..24%'], p: ['M3_3', 'M3_4'] },
    { b: 3, s: 6, id: 'M3_6', name: 'Deep Spring', desc: 'Water from the bottom of the sea. (4 pts)', type: 'notable', mods: ['Health +2..6%'], p: ['M3_2'] },
    { b: 3, s: 7, id: 'M3_7', name: 'Ice Shell', desc: 'The shell freezes hard. (8 pts)', type: 'notable', mods: ['Armor +4..12%'], p: ['M3_4', 'M3_6'] },
    { b: 3, s: 8, id: 'M3_8', name: 'Abyss Ward', desc: 'The deep protects its own. (12 pts)', type: 'keystone', mods: ['Guard +5%'], p: ['M3_5'] }
  ],
  MEDIC: [
    { b: 1, s: 1, id: 'D1_1', name: 'Tidal Mend', desc: 'A surging wave that mends wounds.', type: 'starting', mods: ['Healing +4..20%'], p: [] },
    { b: 1, s: 2, id: 'D1_2', name: 'Aqua Ward', desc: 'A bubble of calm water around you.', type: 'normal', mods: ['Guard +1..5%'], p: ['D1_1'] },
    { b: 1, s: 3, id: 'D1_3', name: 'Serum Infusion', desc: 'A shot of serum after every fight.', type: 'normal', mods: ['Kill heal +1..5%'], p: ['D1_1'] },
    { b: 1, s: 4, id: 'D1_4', name: 'Aquatic Revive', desc: 'Water of life in your veins.', type: 'normal', mods: ['Health +1..5%'], p: ['D1_1', 'D1_2'] },
    { b: 1, s: 5, id: 'D1_5', name: 'Bubble Aegis', desc: 'The bubble hardens to a shield. (4 pts)', type: 'notable', mods: ['Guard +2..6%'], p: ['D1_3', 'D1_4'] },
    { b: 1, s: 6, id: 'D1_6', name: 'Coral Blessing', desc: 'The reef shares its strength. (4 pts)', type: 'notable', mods: ['Health +2..6%'], p: ['D1_2'] },
    { b: 1, s: 7, id: 'D1_7', name: 'Coral Surge', desc: 'Healing that grows like coral. (8 pts)', type: 'notable', mods: ['Healing +8..24%'], p: ['D1_4', 'D1_6'] },
    { b: 1, s: 8, id: 'D1_8', name: 'Deep-Sea Cleansing', desc: 'The deep washes every wound away. (12 pts)', type: 'keystone', mods: ['Healing +20%'], p: ['D1_5'] },
    { b: 2, s: 1, id: 'D2_1', name: 'Drone Tuning', desc: 'Fresh oil and clean water for the drone.', type: 'starting', mods: ['Summon dmg +4..20%'], p: [] },
    { b: 2, s: 2, id: 'D2_2', name: 'Bone Polish', desc: 'The Skeleton Archer likes to shine.', type: 'normal', mods: ['Summon dmg +4..20%'], p: ['D2_1'] },
    { b: 2, s: 3, id: 'D2_3', name: 'Medic Coat', desc: 'Plates sewn into the coat.', type: 'normal', mods: ['Armor +2..10%'], p: ['D2_1'] },
    { b: 2, s: 4, id: 'D2_4', name: 'Steady Hands', desc: 'A surgeon never misses.', type: 'normal', mods: ['Hit chance +1..5%'], p: ['D2_1', 'D2_2'] },
    { b: 2, s: 5, id: 'D2_5', name: 'Overclock', desc: 'The little engine runs hot. (4 pts)', type: 'notable', mods: ['Summon dmg +8..24%'], p: ['D2_3', 'D2_4'] },
    { b: 2, s: 6, id: 'D2_6', name: 'Field Funds', desc: 'Good care has its price. (4 pts)', type: 'notable', mods: ['Gold +8..24%'], p: ['D2_2'] },
    { b: 2, s: 7, id: 'D2_7', name: 'Diving Suit', desc: 'Safe down to the deepest ward. (8 pts)', type: 'notable', mods: ['Armor +4..12%'], p: ['D2_4', 'D2_6'] },
    { b: 2, s: 8, id: 'D2_8', name: 'Living Aquarium', desc: 'Even the fish help. (12 pts)', type: 'keystone', mods: ['Summon dmg +20%'], p: ['D2_5'] },
    { b: 3, s: 1, id: 'D3_1', name: 'Drone Ripple', desc: 'The drone sends out a ripple hurting mobs & healing allies (Starting Active).', type: 'starting', mods: ['Active Skill (ID 2)'], p: [] },
    { b: 3, s: 2, id: 'D3_2', name: 'Wide Ripple', desc: 'The ripple runs further.', type: 'normal', mods: ['Skill area +3..15%'], p: ['D3_1'] },
    { b: 3, s: 3, id: 'D3_3', name: 'Sharp Beam', desc: 'The relic burns brighter.', type: 'normal', mods: ['Weapon damage +2..10%'], p: ['D3_1'] },
    { b: 3, s: 4, id: 'D3_4', name: 'Fast Pulse', desc: 'The next ripple comes sooner.', type: 'normal', mods: ['Skill cooldown -2..10%'], p: ['D3_1', 'D3_2'] },
    { b: 3, s: 5, id: 'D3_5', name: 'Rough Sea', desc: 'The ripple becomes a wave. (4 pts)', type: 'notable', mods: ['Skill damage +6..18%'], p: ['D3_3', 'D3_4'] },
    { b: 3, s: 6, id: 'D3_6', name: 'Lightning Rod', desc: 'Water and lightning, a bad mix. (4 pts)', type: 'notable', mods: ['Crit chance +2..6%'], p: ['D3_2'] },
    { b: 3, s: 7, id: 'D3_7', name: 'Quick Relic', desc: 'The relic hums. (8 pts)', type: 'notable', mods: ['Attack speed +2..6'], p: ['D3_4', 'D3_6'] },
    { b: 3, s: 8, id: 'D3_8', name: 'Eye of the Storm', desc: 'Calm inside, storm outside. (12 pts)', type: 'keystone', mods: ['Skill damage +15%'], p: ['D3_5'] }
  ]
};

const RESEARCH_ENTRIES = [
  // Quests
  { group: 'Research: quests', name: 'Warrior — Shield of the City', description: JSON.stringify({ description: '6-step Land City quest line handed out by Vault Keeper (ID 1). Covers camps, Elder Chimera (elite), and ends with Cetus (boss).', fact: 'Reward includes a rare weapon. Built in V31.' }) },
  { group: 'Research: quests', name: 'Medic — Field Medic', description: JSON.stringify({ description: '6-step Land City quest line with Elder Chimera and Cetus.', fact: 'Reward includes a rare weapon. Built in V31.' }) },
  { group: 'Research: quests', name: 'Rifle & Mage — Poseidonia Lines', description: JSON.stringify({ description: '6-step Water City 1 quest lines with Old Ironjaw (elite) and Kraken (boss).', fact: 'Same reward structure as Land City. Built in V42.' }) },
  // Pots
  { group: 'Research: pots', name: 'Health & Mana Potions', description: JSON.stringify({ description: 'Slot POTION (IDs 981+), 1x1 stackable in backpack, usable by any class.', fact: 'Database rows exist; icons and consumption effects not yet implemented.' }) },
  { group: 'Research: pots', name: '__notes__', description: 'Baseline sustain today: out-of-combat regen 2% HP/s after 5s quiet; kill heals 8% HP. Planned: Rifle gains in-combat HP/s from STR (+0.1/pt); potions will add active recovery.' },
  // Currency System
  { group: 'Research: currency-system', name: '__notes__', description: 'Gold: drops from monsters (0..level*3), recycling plain G1 items (50g), selling Upgrade Stones (200g). Spent on gear upgrades (100 × new level gold) and skill tree reset (500g; stat reset planned at 500g).\n\nUpgrade Stones (Weapon 991 & Armor 992): tradable, stackable, never sold by NPCs. Obtained by salvaging rares (1 stone) or monster drops (max 30/day).\n\nPlayer trading / market planned for Phase 4 with full ACID transactions.' },
  // Economy
  { group: 'Research: economy', name: '__notes__', description: 'CURRENCIES\n- Coins (Gold): primary progression currency — players are always in demand of coins to buy upgrade items, gems, and progression materials.\n- Valuable Coin (working name: "Blue Diamonds"): premium/high-value currency (possibly paid — exact monetization rules to be resolved later).\n\nPOTIONS & CITY LOOP\n- HP Potions are FREE to buy from city NPCs, but players have a carry limit and must return to the city to restock.\n\nPLAYER MARKET & AUCTION\n- Selling gate: Players can sell Rare gear on the Market only after Level 70. Below Level 70, nothing can be sold (players can only buy if available).\n- Bidding: Market gear is expensive; everyone can bid, with a 2-hour bid expiration timer.\n\nFARMING TRIANGLE (PLAYER CHOICE)\n- Normal Mob Spots: Best EXP (low coins).\n- Elites: Less EXP, MORE coins.\n- Bosses: Items + medium EXP + medium coins.' },
  { group: 'Research: economy', name: '__ai_proposal__', description: '1. DUAL-CURRENCY BRIDGE (Lineage 2M / MU Immortal / Diablo Immortal)\n- Coins (Gold) = pure progression sink (gear +0..+50 attempts, skill ranks, gem socketing, respecs) so coins constantly burn out of the economy.\n- Blue Diamonds = high-value Market currency. F2P players earn Blue Diamonds by selling Lv 70+ Rare drops, Upgrade Stones & Chrono Skill Tomes on the Market — keeping F2P players vital to supply.\n- Apply a 5%–10% Market sale tax to prevent long-term inflation.\n\n2. 2-HOUR BIDDING & ANTI-BOT PROTECTIONS (MMO Auction Best Practice)\n- Anti-snipe rule: if a bid lands in the final 60 seconds, extend timer by +2–3 minutes for fair price discovery.\n- Small refundable Coin listing deposit (2%–5%) to block spam listings.\n- Keep the Level 70 sell gate + optional 24h trade lock on newly bought gear to prevent bot flipping.\n\n3. FREE CAPPED HP POTS (City Return Loop)\n- Carry cap creates a healthy 30–45 min farm loop -> return to city -> restock, recycle, upgrade, check Market bids.\n- Keeps cities visibly alive with players instead of everyone AFK forever.\n\n4. FARMING TRIANGLE BALANCE (MU / Lineage 2M)\n- Normal Spots -> XP Specialists (low coins, fuels leveling).\n- Elites -> Coin Specialists (highest Coins/hr + Upgrade Stones, fuels upgrades & bids).\n- Bosses (2-Hour & World) -> Gear/Tome Specialists (Rare/Unique drops + up to 15 XP pots + Chrono Tomes, fuels Market supply & PK contests).\n\n5. FAIR MONETIZATION GUARDRAIL\n- Blue Diamonds can fund convenience, cosmetics, and player-driven Market trade, but never sell exclusive PvP Power stats directly from an NPC shop (avoids Diablo Immortal backlash).' },
  // Guild
  { group: 'Research: guild', name: '__notes__', description: 'GUILD BOSS DUNGEON & AUCTION\n- Guild Master activates the Guild Dungeon when it is time.\n- Guild members enter the dungeon together and fight guild bosses.\n- Bosses drop random loot into a Guild Auction.\n- Guild members can bid and overbid each other for the items.' },
  { group: 'Research: guild', name: '__ai_proposal__', description: '1. GUILD STRUCTURE & ACTIVATION (MU Immortal / Lineage 2M)\n- Roles: Guild Master + Vice-Master/Officers (optional permission to start dungeon if GM is away) + Members.\n- Activation: GM clicks "Open Guild Dungeon" -> 3–5 minute rally banner & teleport button for all online guild members.\n- Cadence: e.g. 2x/week or daily cooldown; boss difficulty scales with Guild Level (or GM picks tier).\n\n2. GUILD LOOT AUCTION & DIVIDEND SPLIT (Lost Ark / Lineage 2M / MU Immortal)\n- Zero ninja-looting: boss drops (Rare/Unique gear, Chrono Skill Tomes, Upgrade Stones, Gems) go straight into the Guild Auction tab.\n- Overbidding: 15–30 min auction window with +1 min anti-snipe extension on last-second bids.\n- Dividend Split (key social glue): Winning bid currency is split evenly among all participating raid members (minus 5%–10% to Guild Treasury/tax). Even members who get outbid walk away richer!\n- Unsold items: automatically roll over to the public World Market after the guild window expires (proceeds still split/treasury).\n\n3. ANTI-EXPLOIT & RETENTION RULES\n- Minimum membership timer (e.g. 24h in guild) before joining Guild Dungeon or bidding, preventing guild-hopping.\n- Guild Level & Perks (non-P2W): daily check-in & dungeon clears grant Guild XP -> unlocks small PvE perks (+5% PvE EXP, +1 HP pot carry limit, higher boss tiers) and Guild vs Guild eligibility.' },
  // Daily Engagement
  { group: 'Research: daily-engagement', name: '__notes__', description: '1. Upgrade Stone monster drop cap: max 30 stones/day per hero (resets midnight UTC; salvaged rares do not count).\n2. Leveling pace caps (Phase 1 to 700): max 2 levels/day from Lv 200–400; 1 level/day (Plus) or 1 level/1.5 days (Free) from Lv 400–700.\n3. Plus monthly subscription: +10% XP + extra perks (no PvP P2W).\n4. Scheduled World Bosses (40s TTK PK contests), Guild vs Guild battles, and built-in Auto-Farming.' }
];

db.exec('BEGIN');
try {
  // Update platforms without wiping existing user notes
  db.prepare('UPDATE games SET platforms = ?, status = ?, updated_at = ? WHERE id = ?')
    .run(JSON.stringify(['Android', 'PC (Editor)']), 'user-edited', now, GID);

  // Clear previous synced data for Atlantis MashUp only
  for (const tbl of ['game_sections', 'roadmap_items', 'todo_items', 'heroes', 'items', 'skills', 'type_entries', 'pvp_modes', 'stat_progress', 'talent_nodes', 'talent_connections']) {
    db.prepare(`DELETE FROM ${tbl} WHERE game_id = ?`).run(GID);
  }

  const insSection = db.prepare('INSERT INTO game_sections (game_id, category, title, status, summary, content, sort_order, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)');
  for (const s of SECTIONS) {
    insSection.run(GID, s.category, s.title, s.status, s.summary, JSON.stringify(s.content), s.sortOrder, now);
  }

  const insRoadmap = db.prepare('INSERT INTO roadmap_items (game_id, phase, phase_order, title, description, done_when, status, steps, sort_order, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)');
  for (const r of ROADMAP) {
    insRoadmap.run(GID, r.phase, r.phaseOrder, r.title, r.description, r.doneWhen, r.status, JSON.stringify(r.steps), r.sortOrder, now);
  }

  const insTodo = db.prepare('INSERT INTO todo_items (game_id, kind, area, title, details, priority, status, decision, source_doc, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)');
  for (const t of TODOS) {
    insTodo.run(GID, t.kind, t.area, t.title, t.details, t.priority, t.status, '', t.sourceDoc, now);
  }

  const heroIdByName = new Map();
  const insHero = db.prepare('INSERT INTO heroes (game_id, name, hero_class, description, primary_attribute, updated_at) VALUES (?, ?, ?, ?, ?, ?)');
  for (const h of HEROES) {
    const r = insHero.run(GID, h.name, h.heroClass, h.description, h.primaryAttribute, now);
    heroIdByName.set(h.name, Number(r.lastInsertRowid));
  }

  const insItem = db.prepare('INSERT INTO items (game_id, hero_id, name, description, dmg_min, dmg_max, options, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)');
  for (const it of ITEMS) {
    insItem.run(GID, it.hero ? heroIdByName.get(it.hero) : null, it.name, it.description, it.dmgMin, it.dmgMax, it.options, now);
  }

  const insSkill = db.prepare('INSERT INTO skills (game_id, hero_id, name, description, icon_url, source_url, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?)');
  for (const sk of SKILLS) {
    insSkill.run(GID, heroIdByName.get(sk.hero), sk.name, sk.description, '', '', now);
  }

  const insType = db.prepare('INSERT INTO type_entries (game_id, group_name, name, description, updated_at) VALUES (?, ?, ?, ?, ?)');
  for (const ty of [...TYPES, ...RESEARCH_ENTRIES]) {
    insType.run(GID, ty.group, ty.name, ty.description, now);
  }

  const insPvp = db.prepare('INSERT INTO pvp_modes (game_id, name, who_can_attack, description, source, updated_at) VALUES (?, ?, ?, ?, ?, ?)');
  for (const p of PVP_MODES) {
    insPvp.run(GID, p.name, p.whoCanAttack, p.description, p.source, now);
  }

  const insStat = db.prepare('INSERT INTO stat_progress (game_id, hero_id, hero_class, level, stat_name, stat_value, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?)');
  for (const sp of STAT_PROGRESS) {
    insStat.run(GID, null, sp.cls, sp.level, sp.stat, sp.val, now);
  }

  const insNode = db.prepare('INSERT INTO talent_nodes (game_id, hero_class, node_id, name, description, x, y, type, stat_modifiers, is_starting, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)');
  const insConn = db.prepare('INSERT INTO talent_connections (game_id, hero_class, from_node, to_node, updated_at) VALUES (?, ?, ?, ?, ?)');
  for (const [cls, nodes] of Object.entries(TALENT_TREES)) {
    for (const n of nodes) {
      const [bx, by] = SPOT_XY[n.s];
      const x = (n.b - 2) * 340 + bx;
      const y = by;
      insNode.run(GID, cls, n.id, n.name, n.desc, x, y, n.type, JSON.stringify(n.mods), n.type === 'starting' ? 1 : 0, now);
      for (const parent of n.p) {
        insConn.run(GID, cls, parent, n.id, now);
      }
    }
  }

  db.exec('COMMIT');
  console.log(`Synced Atlantis MashUp (game_id=${GID}):`);
  console.log(`  sections=${SECTIONS.length}, roadmap=${ROADMAP.length}, todos=${TODOS.length}`);
  console.log(`  heroes=${HEROES.length}, items=${ITEMS.length}, skills=${SKILLS.length}, types=${TYPES.length + RESEARCH_ENTRIES.length}`);
  console.log(`  pvp=${PVP_MODES.length}, stat_progress=${STAT_PROGRESS.length}, talent_nodes=${Object.values(TALENT_TREES).flat().length}`);
} catch (e) {
  db.exec('ROLLBACK');
  console.error(e);
  process.exit(1);
}
