// Seeds the proposed AtlantiX Online (game_id = 10) skill sets with Lv 1 Core
// and Lv 100 / 200 / 300 / 400 A-vs-B tradeoffs. Only updates skills for game_id = 10.
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { openDb } from './db.mjs';

const here = path.dirname(fileURLToPath(import.meta.url));
const dbFile = process.env.WORKBENCH_DB || path.join(here, 'data', 'workbench.db');
const db = openDb(dbFile);
const now = new Date().toISOString();

const GID = 10;
const heroes = db.prepare('SELECT id, name, hero_class FROM heroes WHERE game_id = ?').all(GID);
const heroId = key => {
  const h = heroes.find(x => x.hero_class.toUpperCase() === key || x.name.toUpperCase() === key);
  if (!h) throw new Error('Hero not found for ' + key);
  return h.id;
};

const COST_STD = 'Chrono Skill Tomes + Gold (long grind, drops/market)';

const SKILLS = [
  // ======================== MAGE (up to ~7 skills, 5–6 active slots) ========================
  {
    hero: 'MAGE', name: 'Lightning Chain', unlock: 1, kind: 'active', role: 'offensive', choice: '',
    cd: 1.8, range: 5, radius: 3, maxRank: 10, cost: COST_STD,
    desc: 'Core base magic hit with a short cooldown. Fires a bolt that chains to 3–4 nearby enemies, dealing magic damage (scales with Energy and rank).'
  },
  {
    hero: 'MAGE', name: 'Teleport (Blink)', unlock: 1, kind: 'active', role: 'utility', choice: '',
    cd: 8, range: 4, radius: 0, maxRank: 10, cost: COST_STD,
    desc: 'Instantly teleports the Mage a few grid tiles in the chosen direction. Essential for dodging boss telegraphs and escaping melee engagements. Higher ranks reduce cooldown slightly.'
  },
  {
    hero: 'MAGE', name: 'Frost Lock (Enroot)', unlock: 100, kind: 'active', role: 'control', choice: 'Option A',
    cd: 10, range: 5, radius: 0, maxRank: 10, cost: COST_STD,
    desc: 'Freezes a single target in place for 1.5–2 seconds (rooted, cannot move). Ideal for PvP kiting against Warriors or locking down fast elites.'
  },
  {
    hero: 'MAGE', name: 'Mana Barrier', unlock: 100, kind: 'active', role: 'defensive', choice: 'Option B',
    cd: 14, range: 0, radius: 0, maxRank: 10, cost: COST_STD,
    desc: 'Wraps the Mage in an Energy-scaled shield for 4 seconds that absorbs incoming damage. Safer pick for heavy AFK farming and crowd fights.'
  },
  {
    hero: 'MAGE', name: 'Arcane Shockwave (AoE Stun)', unlock: 200, kind: 'active', role: 'control', choice: 'Option A',
    cd: 14, range: 4.5, radius: 2.5, maxRank: 10, cost: COST_STD,
    desc: 'Releases a shockwave at the target area that stuns all enemies hit for 1.2–1.5 seconds and deals magic damage. High impact in PvP and boss packs.'
  },
  {
    hero: 'MAGE', name: 'Riptide Vortex (AoE Slow)', unlock: 200, kind: 'active', role: 'offensive', choice: 'Option B',
    cd: 12, range: 5, radius: 3, maxRank: 10, cost: COST_STD,
    desc: 'Creates a swirling water zone for 4 seconds that slows enemies inside and pulses continuous magic damage. Stronger sustained farming control.'
  },
  {
    hero: 'MAGE', name: 'Abyssal Meteor (Heavy Nuke)', unlock: 300, kind: 'active', role: 'offensive', choice: 'Option A',
    cd: 18, range: 5.5, radius: 3, maxRank: 10, cost: COST_STD,
    desc: 'Slow-cast, high-cooldown, massive-damage spell. Locks the ground tile and drops an arcane meteor after a short delay for devastating AoE magic damage.'
  },
  {
    hero: 'MAGE', name: 'Chain Overload', unlock: 300, kind: 'passive', role: 'offensive', choice: 'Option B',
    cd: 0, range: 0, radius: 0, maxRank: 10, cost: COST_STD,
    desc: 'Passive mastery for Lightning Chain: adds +2 extra jumps and increases damage per jump. Turns the Mage into a relentless pack-farming machine.'
  },
  {
    hero: 'MAGE', name: 'Temporal Echo', unlock: 400, kind: 'active', role: 'utility', choice: 'Option A',
    cd: 24, range: 0, radius: 0, maxRank: 10, cost: COST_STD,
    desc: 'Halves the cooldown of your next cast spell (or echoes a second weaker cast at high rank). Explosive burst window for PvP and 40s bosses.'
  },
  {
    hero: 'MAGE', name: 'Deep Focus', unlock: 400, kind: 'passive', role: 'offensive', choice: 'Option B',
    cd: 0, range: 0, radius: 0, maxRank: 10, cost: COST_STD,
    desc: 'Standing still for 2 seconds grants bonus Magic Damage and Double/Fatal strike chance until you move. High-risk, high-reward turret playstyle.'
  },

  // ======================== MEDIC (5 castable skills + drone/beam) ========================
  {
    hero: 'MEDIC', name: 'Healing Bounce Beam', unlock: 1, kind: 'offhand', role: 'offensive', choice: '',
    cd: 0, range: 6, radius: 3, maxRank: 10, cost: COST_STD,
    desc: 'Basic magic weapon beam (range 6). Hits the enemy and bounces up to 3 tiles to heal the most-hurt ally (Skeleton Archer or other hero) for 40% of damage dealt.'
  },
  {
    hero: 'MEDIC', name: 'Water Drone & Skeleton Archer', unlock: 1, kind: 'offhand', role: 'utility', choice: '',
    cd: 0, range: 7, radius: 0, maxRank: 10, cost: COST_STD,
    desc: 'Autonomous offhand duo on independent clocks: Drone fires every 2.2s (35% roll); Skeleton Archer has 60% hero HP, fires every 2.8s (90% roll), respawns in 30s.'
  },
  {
    hero: 'MEDIC', name: 'Healing Ward', unlock: 1, kind: 'active', role: 'defensive', choice: '',
    cd: 12, range: 4, radius: 3, maxRank: 10, cost: COST_STD,
    desc: 'Places an AoE Healing Ward on the ground for 6 seconds that pulses healing over time to all allies standing inside the radius.'
  },
  {
    hero: 'MEDIC', name: 'Battle Stim (DMG Buff)', unlock: 100, kind: 'active', role: 'buff', choice: 'Option A',
    cd: 18, range: 0, radius: 5, maxRank: 10, cost: COST_STD,
    desc: 'Party offense buffer: boosts physical & magic damage of the Medic and nearby allies (+12% to +25% by rank) for 15 seconds. Higher-rank buff takes priority.'
  },
  {
    hero: 'MEDIC', name: 'Overclock Drone', unlock: 100, kind: 'active', role: 'offensive', choice: 'Option B',
    cd: 16, range: 0, radius: 0, maxRank: 10, cost: COST_STD,
    desc: 'Solo-farm alternative: supercharges the Water Drone and Skeleton Archer for 10 seconds (+attack speed and +damage).'
  },
  {
    hero: 'MEDIC', name: 'Aegis Shell (DEF Buff)', unlock: 200, kind: 'active', role: 'buff', choice: 'Option A',
    cd: 18, range: 0, radius: 5, maxRank: 10, cost: COST_STD,
    desc: 'Party defense buffer: boosts Armor and Magic Armor of the Medic and nearby allies (+15% to +35% by rank) for 15 seconds. Essential for bosses and Guild PvP.'
  },
  {
    hero: 'MEDIC', name: 'Purify Wave', unlock: 200, kind: 'active', role: 'defensive', choice: 'Option B',
    cd: 14, range: 0, radius: 4, maxRank: 10, cost: COST_STD,
    desc: 'Cleanses Poison, Burn, Bleed, Slow, and Sunder from nearby allies and delivers an instant burst heal.'
  },
  {
    hero: 'MEDIC', name: 'Drone Ripple', unlock: 300, kind: 'active', role: 'offensive', choice: 'Option A',
    cd: 10, range: 4.5, radius: 3.5, maxRank: 10, cost: COST_STD,
    desc: 'The Drone emits a wide energy ripple that damages enemies and heals allies inside the wave.'
  },
  {
    hero: 'MEDIC', name: 'Venom Serum', unlock: 300, kind: 'active', role: 'control', choice: 'Option B',
    cd: 12, range: 5, radius: 2.5, maxRank: 10, cost: COST_STD,
    desc: 'Throws a serum flask creating a zone that applies Poison DoT and reduces enemy armor/magic armor for 6 seconds.'
  },
  {
    hero: 'MEDIC', name: 'Sanctuary Dome', unlock: 400, kind: 'active', role: 'defensive', choice: 'Option A',
    cd: 26, range: 3, radius: 2.5, maxRank: 10, cost: COST_STD,
    desc: 'Places a protective shelter on a tile for 5 seconds that heals allies and cuts incoming ranged & boss spell damage.'
  },
  {
    hero: 'MEDIC', name: 'Emergency Lifeline', unlock: 400, kind: 'active', role: 'defensive', choice: 'Option B',
    cd: 30, range: 6, radius: 0, maxRank: 10, cost: COST_STD,
    desc: 'Grants a massive emergency shield and rapid heal to the lowest-HP ally (or self) to survive lethal PvP or boss bursts.'
  },

  // ======================== RIFLE / SNIPER (3 active skills + strong passives) ========================
  {
    hero: 'RIFLE', name: 'Water Revolver (Auto-Shot)', unlock: 1, kind: 'offhand', role: 'offensive', choice: '',
    cd: 0, range: 7, radius: 0, maxRank: 10, cost: COST_STD,
    desc: 'Offhand holster pistol that automatically fires a 2x damage shot every 2.5 rifle intervals (takes half a turn, never simultaneous with a rifle shot).'
  },
  {
    hero: 'RIFLE', name: 'Bloody Grenade', unlock: 1, kind: 'active', role: 'offensive', choice: '',
    cd: 9, range: 6.5, radius: 2.5, maxRank: 10, cost: COST_STD,
    desc: 'Throws an explosive grenade at the target tile that detonates after 0.6s for AoE physical damage (scaled by hero damage multiplier, replacing test flat 5000).'
  },
  {
    hero: 'RIFLE', name: 'Concussive Rounds (Low-Chance Bash)', unlock: 100, kind: 'passive', role: 'control', choice: 'Option A',
    cd: 0, range: 0, radius: 0, maxRank: 10, cost: COST_STD,
    desc: 'Very low chance (~4% to 8% by rank) on basic rifle shots to Bash/stun the target for 0.8 seconds with bonus physical damage. Strong in 1v1 PvP and boss interrupts.'
  },
  {
    hero: 'RIFLE', name: 'Explosive Rounds (Splash)', unlock: 100, kind: 'passive', role: 'offensive', choice: 'Option B',
    cd: 0, range: 0, radius: 1.5, maxRank: 10, cost: COST_STD,
    desc: 'Basic rifle shots splash 25%–40% of their damage to enemies within 1.5 tiles of the target. Premier AFK camp-farming choice.'
  },
  {
    hero: 'RIFLE', name: 'Rage (Attack Speed Surge)', unlock: 200, kind: 'active', role: 'buff', choice: 'Option A',
    cd: 18, range: 0, radius: 0, maxRank: 10, cost: COST_STD,
    desc: 'Enters a focused firing frenzy for 6 seconds, dramatically boosting Attack Speed (+30% to +55% by rank) for huge single-target and revolver DPS.'
  },
  {
    hero: 'RIFLE', name: 'Evasive Roll', unlock: 200, kind: 'active', role: 'utility', choice: 'Option B',
    cd: 10, range: 3, radius: 0, maxRank: 10, cost: COST_STD,
    desc: 'Tactical roll 2–3 tiles away from danger plus a brief movement speed boost. Keeps Sniper alive against Warrior Charge Rush or boss AoE.'
  },
  {
    hero: 'RIFLE', name: 'Mortar Nuke', unlock: 300, kind: 'active', role: 'offensive', choice: 'Option A',
    cd: 20, range: 7, radius: 3.5, maxRank: 10, cost: COST_STD,
    desc: 'Fires a heavy mortar shell high into the sky; after a 1-second flight delay it impacts for massive AoE physical damage across a wide radius. Big CD, huge payoff.'
  },
  {
    hero: 'RIFLE', name: 'Piercing Snipe', unlock: 300, kind: 'active', role: 'offensive', choice: 'Option B',
    cd: 12, range: 7.5, radius: 0, maxRank: 10, cost: COST_STD,
    desc: 'High-velocity single-target shot that ignores a large share of target Armor. Built for 40s bosses and armored Warrior duels.'
  },
  {
    hero: 'RIFLE', name: 'Deadeye Precision', unlock: 400, kind: 'passive', role: 'offensive', choice: 'Option A',
    cd: 0, range: 0, radius: 0, maxRank: 10, cost: COST_STD,
    desc: 'Shots hitting targets more than 4 tiles away gain bonus Double and Fatal strike chance. Rewards keeping distance.'
  },
  {
    hero: 'RIFLE', name: 'Combat Hardened', unlock: 400, kind: 'passive', role: 'defensive', choice: 'Option B',
    cd: 0, range: 0, radius: 0, maxRank: 10, cost: COST_STD,
    desc: 'Amplifies the Rifle\'s Strength-based in-combat health regeneration and reduces incoming damage while major skills are on cooldown.'
  },

  // ======================== WARRIOR (3 active skills + strong passives) ========================
  {
    hero: 'WARRIOR', name: 'Weapon Bounce', unlock: 1, kind: 'passive', role: 'offensive', choice: '',
    cd: 0, range: 2, radius: 3, maxRank: 10, cost: COST_STD,
    desc: 'Every landing normal hit sends a flying copy of the Warrior\'s weapon bouncing to nearby enemies (3-tile jump, 40% damage per hit; bounces scale with rank).'
  },
  {
    hero: 'WARRIOR', name: 'Underpass Rush (Charge Stun)', unlock: 1, kind: 'active', role: 'control', choice: '',
    cd: 10, range: 4.5, radius: 1.5, maxRank: 10, cost: COST_STD,
    desc: 'Rushes forward rapidly, passing low/under every enemy in his path and stunning everyone he passes through for 1.2 seconds. Signature gap-closer and crowd initiator.'
  },
  {
    hero: 'WARRIOR', name: 'War Cry (DMG Boost Aura)', unlock: 100, kind: 'active', role: 'buff', choice: 'Option A',
    cd: 20, range: 0, radius: 5, maxRank: 10, cost: COST_STD,
    desc: 'Boosts the Warrior\'s own damage by +30% (scales with rank) and grants +5% damage to nearby ally heroes for 15s.\nStacking rule: when multiple Warriors cast War Cry, the highest-upgraded aura always stays active (a weaker cast never overwrites a stronger rank, even if the stronger one is close to expiring).'
  },
  {
    hero: 'WARRIOR', name: 'Iron Fortress', unlock: 100, kind: 'active', role: 'defensive', choice: 'Option B',
    cd: 18, range: 0, radius: 0, maxRank: 10, cost: COST_STD,
    desc: 'Braces for 6 seconds, reducing all incoming damage by 30%–45% and reflecting part of melee hits. Tanky alternative to War Cry for boss holding.'
  },
  {
    hero: 'WARRIOR', name: 'Twin Blade Mastery', unlock: 200, kind: 'passive', role: 'offensive', choice: 'Option A',
    cd: 0, range: 0, radius: 0, maxRank: 10, cost: COST_STD,
    desc: 'Specializes in Dual Swords: grants extra Attack Speed and increases Weapon Bounce damage %.'
  },
  {
    hero: 'WARRIOR', name: 'Bulwark Guard', unlock: 200, kind: 'passive', role: 'defensive', choice: 'Option B',
    cd: 0, range: 0, radius: 0, maxRank: 10, cost: COST_STD,
    desc: 'Specializes in Sword + Shield: grants bonus Armor, block reduction, and shortens Underpass Rush cooldown.'
  },
  {
    hero: 'WARRIOR', name: 'Seismic Slam', unlock: 300, kind: 'active', role: 'offensive', choice: 'Option A',
    cd: 12, range: 2, radius: 2.5, maxRank: 10, cost: COST_STD,
    desc: 'Slams the ground for heavy physical AoE damage and applies Sunder (reduces enemy Armor for 5 seconds). Synergizes with Underpass Rush.'
  },
  {
    hero: 'WARRIOR', name: 'Bloodlust Whirl', unlock: 300, kind: 'active', role: 'defensive', choice: 'Option B',
    cd: 14, range: 0, radius: 2.5, maxRank: 10, cost: COST_STD,
    desc: 'Spins rapidly around himself dealing AoE physical damage and healing for a percentage of damage dealt. Strong sustain in dense mob camps.'
  },
  {
    hero: 'WARRIOR', name: 'Unstoppable Vanguard', unlock: 400, kind: 'passive', role: 'utility', choice: 'Option A',
    cd: 0, range: 0, radius: 0, maxRank: 10, cost: COST_STD,
    desc: 'Grants 2 seconds of CC immunity (ignores stun/root/slow) right after Underpass Rush, plus bonus Fatal chance against stunned enemies.'
  },
  {
    hero: 'WARRIOR', name: 'Titan\'s Endurance', unlock: 400, kind: 'passive', role: 'defensive', choice: 'Option B',
    cd: 0, range: 0, radius: 0, maxRank: 10, cost: COST_STD,
    desc: 'Substantially boosts maximum Health and on-kill healing for surviving endgame bosses and 40-player PvP clashes.'
  }
];

db.exec('BEGIN');
try {
  db.prepare('DELETE FROM skills WHERE game_id = ?').run(GID);
  const ins = db.prepare(`INSERT INTO skills
    (game_id, hero_id, name, description, icon_url, source_url, unlock_level, skill_kind, role, tradeoff_choice, cooldown_sec, range_tiles, radius_tiles, max_rank, upgrade_cost, updated_at)
    VALUES (?, ?, ?, ?, '', '', ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`);
  for (const s of SKILLS) {
    ins.run(GID, heroId(s.hero), s.name, s.desc, s.unlock, s.kind, s.role, s.choice, s.cd, s.range, s.radius, s.maxRank, s.cost, now);
  }
  db.exec('COMMIT');
  console.log(`Seeded ${SKILLS.length} structured skills for AtlantiX Online (game_id=${GID}).`);
} catch (e) {
  db.exec('ROLLBACK');
  console.error(e);
  process.exit(1);
}
