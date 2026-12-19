// Path of Exile passive tree import: real nodes, positions and links from GGG's public skilltree export.
// Source: https://raw.githubusercontent.com/grindinggear/skilltree-export/master/data.json, saved in server/import/poe-tree.json.
// Usage (from arpg-design-workbench): node server/import-poe.mjs [--fetch]
// Re-running replaces the imported tree (classes "Passive Tree" and each ascendancy). The sample trees stay.
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { openDb } from './db.mjs';

const here = path.dirname(fileURLToPath(import.meta.url));
const importDir = path.join(here, 'import');
const dbFile = process.env.WORKBENCH_DB || path.join(here, 'data', 'workbench.db');
const SOURCE = 'https://raw.githubusercontent.com/grindinggear/skilltree-export/master/data.json';
const GAME_NAME = 'Path of Exile';
const BASE_CLASS = 'Passive Tree';

async function fetchSource() {
  mkdirSync(importDir, { recursive: true });
  const res = await fetch(SOURCE);
  if (!res.ok) throw new Error(`Fetch failed: HTTP ${res.status}`);
  writeFileSync(path.join(importDir, 'poe-tree.json'), await res.text());
  console.log('fetched poe-tree.json');
}

// Node position: the group centre plus the node's place on its orbit (same maths as the official tree).
function position(node, groups, orbitRadii, skillsPerOrbit) {
  const g = groups[node.group];
  if (!g) return null;
  if (!node.orbit) return { x: g.x, y: g.y };
  const r = orbitRadii[node.orbit];
  const count = skillsPerOrbit[node.orbit];
  if (r === undefined || !count) return null;
  const angle = (2 * Math.PI * node.orbitIndex) / count;
  return { x: g.x + r * Math.sin(angle), y: g.y - r * Math.cos(angle) };
}

function nodeType(n) {
  if (n.classStartIndex !== undefined && !n.ascendancyName) return 'starting';
  if (n.ascendancyName) return 'ascendancy';
  if (n.isKeystone) return 'keystone';
  if (n.isNotable) return 'notable';
  if (n.isJewelSocket) return 'jewel';
  return 'normal';
}

async function main() {
  if (process.argv.includes('--fetch')) await fetchSource();
  const file = path.join(importDir, 'poe-tree.json');
  if (!existsSync(file)) throw new Error(`Missing ${file}. Run with --fetch first.`);
  const tree = JSON.parse(readFileSync(file, 'utf8'));
  const { orbitRadii, skillsPerOrbit } = tree.constants;

  // Keep nodes that have a name and a place on the tree. Masteries and proxies are left out.
  const kept = new Map();
  for (const [key, n] of Object.entries(tree.nodes)) {
    if (!n.name || n.isMastery || n.isProxy || n.group === undefined) continue;
    const pos = position(n, tree.groups, orbitRadii, skillsPerOrbit);
    if (!pos) continue;
    const heroClass = n.ascendancyName || BASE_CLASS;
    kept.set(String(key), { ...n, pos, heroClass, type: nodeType(n) });
  }

  const db = openDb(dbFile);
  const now = new Date().toISOString();
  let game = db.prepare('SELECT * FROM games WHERE name = ?').get(GAME_NAME);
  if (!game) {
    const r = db.prepare('INSERT INTO games (name, link, platforms, release_year, status, notes, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?)')
      .run(GAME_NAME, 'https://www.pathofexile.com/', JSON.stringify(['PC', 'Console']), 2013, 'researched', '', now);
    game = db.prepare('SELECT * FROM games WHERE id = ?').get(Number(r.lastInsertRowid));
  }
  const gid = game.id;
  const classes = [...new Set([...kept.values()].map(n => n.heroClass))];

  db.exec('BEGIN;');
  try {
    for (const c of classes) {
      db.prepare('DELETE FROM talent_connections WHERE game_id = ? AND hero_class = ?').run(gid, c);
      db.prepare('DELETE FROM talent_nodes WHERE game_id = ? AND hero_class = ?').run(gid, c);
    }
    const insertNode = db.prepare(`INSERT INTO talent_nodes (game_id, hero_class, node_id, name, description, x, y, type, stat_modifiers, is_starting, updated_at)
                                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, '[]', ?, ?)`);
    for (const [key, n] of kept) {
      const x = Math.round(n.pos.x * 10) / 10, y = Math.round(n.pos.y * 10) / 10;
      insertNode.run(gid, n.heroClass, 'poe-' + key, n.name, (n.stats || []).join('\n'), x, y, n.type, n.type === 'starting' ? 1 : 0, now);
    }

    // Links: each pair once, and only inside one class (cross-class links are not drawn).
    const insertLink = db.prepare('INSERT INTO talent_connections (game_id, hero_class, from_node, to_node, updated_at) VALUES (?, ?, ?, ?, ?)');
    const seen = new Set();
    let links = 0;
    for (const [key, n] of kept) {
      for (const outKey of n.out || []) {
        const other = kept.get(String(outKey));
        if (!other || other.heroClass !== n.heroClass) continue;
        const pair = [key, String(outKey)].sort().join('-');
        if (seen.has(pair)) continue;
        seen.add(pair);
        insertLink.run(gid, n.heroClass, 'poe-' + key, 'poe-' + outKey, now);
        links++;
      }
    }

    db.exec('COMMIT;');
    const byClass = classes.map(c => `${c}: ${[...kept.values()].filter(n => n.heroClass === c).length}`).join(', ');
    console.log(`Path of Exile: ${kept.size} nodes, ${links} links. ${byClass}`);
  } catch (e) {
    db.exec('ROLLBACK;');
    throw e;
  }
}

main().catch(e => {
  console.error(e.message);
  process.exit(1);
});
