// Dota 2 import: heroes, skills (one hero each) and type groups, into the "Dota 2" game.
// Source: OpenDota public constants (https://api.opendota.com/api/constants/...), saved in server/import/.
// Usage (from arpg-design-workbench): node server/import-dota2.mjs [--fetch]
// Re-running replaces the Dota 2 heroes, skills and type entries; other games are not touched.
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { openDb } from './db.mjs';

const here = path.dirname(fileURLToPath(import.meta.url));
const importDir = path.join(here, 'import');
const dbFile = process.env.WORKBENCH_DB || path.join(here, 'data', 'workbench.db');
const SOURCES = ['heroes', 'abilities', 'hero_abilities'];
const GAME_NAME = 'Dota 2';

// Descriptions for the damage types that appear in the scraped data. Written by hand, not scraped.
const DAMAGE_TYPE_NOTES = {
  Physical: 'Reduced by the target\'s armor. Used by attacks and many abilities.',
  Magical: 'Reduced by the target\'s magic resistance.',
  Pure: 'Ignores armor and magic resistance.',
  'HP Removal': 'Removes health directly, ignoring armor, magic resistance and most other mitigation.',
  Universal: 'Damage type for abilities that deal both physical and magical damage.'
};

// Hand-written for now. Check against the Dota 2 wiki before relying on them.
const ARMOR_TYPES = [
  ['Hero', 'Armor type of heroes.'],
  ['Basic', 'Armor type of most basic units.'],
  ['Fortified', 'Armor type of structures and some strong units.'],
  ['Heavy', 'Armor type of heavy units.'],
  ['Medium', 'Armor type of medium units.'],
  ['Light', 'Armor type of light units.'],
  ['Unarmored', 'Units with no armor type reduction.']
];

const MAGIC_TYPES = [
  ['Basic Dispel', 'Removes some buffs and debuffs from a unit.'],
  ['Strong Dispel', 'Removes most buffs and debuffs from a unit.'],
  ['Spell Immunity', 'Blocks targeted spells and some debuffs.']
];

const ATTR_MAP = { str: 'STR', agi: 'AGI', int: 'INT', all: 'UNI' };

async function fetchSources() {
  mkdirSync(importDir, { recursive: true });
  for (const name of SOURCES) {
    const res = await fetch(`https://api.opendota.com/api/constants/${name}`);
    if (!res.ok) throw new Error(`Fetch ${name} failed: HTTP ${res.status}`);
    writeFileSync(path.join(importDir, `dota2-${name}.json`), await res.text());
    console.log(`fetched ${name}`);
  }
}

function load(name) {
  const file = path.join(importDir, `dota2-${name}.json`);
  if (!existsSync(file)) throw new Error(`Missing ${file}. Run with --fetch first.`);
  return JSON.parse(readFileSync(file, 'utf8'));
}

// Abilities that count as skills: named, not talents (special_bonus_*), not hidden helper entries.
function isSkill(internalName, ability) {
  if (!ability || !ability.dname) return false;
  if (internalName.startsWith('special_bonus')) return false;
  if (internalName === 'generic_hidden' || internalName.includes('hidden')) return false;
  return true;
}

async function main() {
  if (process.argv.includes('--fetch')) await fetchSources();

  const heroes = load('heroes');
  const abilities = load('abilities');
  const heroAbilities = load('hero_abilities');

  const db = openDb(dbFile);
  const now = new Date().toISOString();

  let game = db.prepare('SELECT * FROM games WHERE name = ?').get(GAME_NAME);
  if (!game) {
    const r = db.prepare('INSERT INTO games (name, link, platforms, release_year, status, notes, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?)')
      .run(GAME_NAME, 'https://www.dota2.com/', JSON.stringify(['PC']), 2013, 'researched', 'Heroes, skills and type groups imported from the OpenDota constants.', now);
    game = db.prepare('SELECT * FROM games WHERE id = ?').get(Number(r.lastInsertRowid));
  }
  const gid = game.id;

  db.exec('BEGIN;');
  try {
    db.prepare('DELETE FROM skills WHERE game_id = ?').run(gid);
    db.prepare('DELETE FROM type_entries WHERE game_id = ?').run(gid);
    db.prepare('DELETE FROM heroes WHERE game_id = ?').run(gid);

    const insertHero = db.prepare('INSERT INTO heroes (game_id, name, hero_class, description, primary_attribute, updated_at) VALUES (?, ?, ?, ?, ?, ?)');
    const heroRowByKey = new Map();
    const heroList = Object.values(heroes).sort((a, b) => a.localized_name.localeCompare(b.localized_name));
    for (const h of heroList) {
      const attr = ATTR_MAP[h.primary_attr] || 'UNI';
      const roles = (h.roles || []).join(', ');
      const description = `${h.attack_type || 'Unknown'} hero.`;
      const r = insertHero.run(gid, h.localized_name, roles, description, attr, now);
      heroRowByKey.set(h.name, Number(r.lastInsertRowid));
    }

    const insertSkill = db.prepare('INSERT INTO skills (game_id, hero_id, name, description, updated_at) VALUES (?, ?, ?, ?, ?)');
    const damageTypes = new Set();
    let skillCount = 0;
    for (const [heroKey, entry] of Object.entries(heroAbilities)) {
      const heroId = heroRowByKey.get(heroKey) ?? null;
      for (const internal of entry.abilities || []) {
        const ability = abilities[internal];
        if (!isSkill(internal, ability)) continue;
        insertSkill.run(gid, heroId, ability.dname, ability.desc || '', now);
        skillCount++;
        if (typeof ability.dmg_type === 'string' && ability.dmg_type) damageTypes.add(ability.dmg_type);
      }
    }

    const insertType = db.prepare('INSERT INTO type_entries (game_id, group_name, name, description, updated_at) VALUES (?, ?, ?, ?, ?)');
    for (const t of [...damageTypes].sort()) insertType.run(gid, 'Damage Type', t, DAMAGE_TYPE_NOTES[t] || '', now);
    for (const [name, description] of ARMOR_TYPES) insertType.run(gid, 'Armor Type', name, description, now);
    for (const [name, description] of MAGIC_TYPES) insertType.run(gid, 'Magic Type', name, description, now);

    db.exec('COMMIT;');
    console.log(`Dota 2: ${heroList.length} heroes, ${skillCount} skills, ${damageTypes.size} damage types, ${ARMOR_TYPES.length} armor types, ${MAGIC_TYPES.length} magic types.`);
  } catch (e) {
    db.exec('ROLLBACK;');
    throw e;
  }
}

main().catch(e => {
  console.error(e.message);
  process.exit(1);
});
