// Diablo Immortal skills: loads server/import/di-skills.tsv (scraped from the Diablo Immortal wiki Skills page).
// Creates one hero per class under "Diablo Immortal", then one skill per row with its icon and source page.
// Re-running replaces only the skills whose source is the wiki; skills added by hand are kept.
// Usage (from arpg-design-workbench): node server/import-di-skills.mjs
import { existsSync, readFileSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { openDb } from './db.mjs';

const here = path.dirname(fileURLToPath(import.meta.url));
const dbFile = process.env.WORKBENCH_DB || path.join(here, 'data', 'workbench.db');
const file = path.join(here, 'import', 'di-skills.tsv');
const GAME_NAME = 'Diablo Immortal';
const WIKI = 'https://diabloimmortal.wiki.fextralife.com/';
const UNSPECIFIED_ATTRIBUTE = 'UNI'; // the wiki gives no primary attribute per class

if (!existsSync(file)) throw new Error(`Missing ${file}`);
const lines = readFileSync(file, 'utf8').split(/\r?\n/).filter(Boolean);
const [header, ...rows] = lines;
if (header !== 'name\ticon\tpage\tclass\teffect') throw new Error('Unexpected header in di-skills.tsv');

const parsed = rows.map((line, i) => {
  const [name, icon, page, cls, ...rest] = line.split('\t');
  const effect = rest.join('\t').trim();
  if (!name || !cls) throw new Error(`Row ${i + 2}: name and class are required`);
  return { name: name.trim(), iconUrl: (icon || '').trim(), sourceUrl: (page || '').trim(), heroClass: cls.trim(), description: effect };
});

const db = openDb(dbFile);
const game = db.prepare('SELECT * FROM games WHERE name = ?').get(GAME_NAME);
if (!game) throw new Error(`No game named "${GAME_NAME}" in the database.`);
const gid = game.id;
const now = new Date().toISOString();

db.exec('BEGIN;');
try {
  const classes = [...new Set(parsed.map(s => s.heroClass))];
  const heroIdByClass = new Map();
  for (const c of classes) {
    let hero = db.prepare('SELECT * FROM heroes WHERE game_id = ? AND name = ?').get(gid, c);
    if (!hero) {
      const r = db.prepare('INSERT INTO heroes (game_id, name, hero_class, description, primary_attribute, updated_at) VALUES (?, ?, ?, ?, ?, ?)')
        .run(gid, c, c, '', UNSPECIFIED_ATTRIBUTE, now);
      hero = { id: Number(r.lastInsertRowid) };
    }
    heroIdByClass.set(c, hero.id);
  }

  const removed = db.prepare('DELETE FROM skills WHERE game_id = ? AND source_url LIKE ?').run(gid, WIKI + '%').changes;
  const insert = db.prepare('INSERT INTO skills (game_id, hero_id, name, description, icon_url, source_url, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?)');
  for (const s of parsed) {
    insert.run(gid, heroIdByClass.get(s.heroClass), s.name, s.description, s.iconUrl, s.sourceUrl, now);
  }
  db.exec('COMMIT;');

  const withIcon = parsed.filter(s => s.iconUrl).length;
  console.log(`Diablo Immortal: removed ${removed} old wiki skills, added ${parsed.length} skills (${withIcon} with icons) for ${classes.length} classes.`);
} catch (e) {
  db.exec('ROLLBACK;');
  console.error(e.message);
  process.exit(1);
}
