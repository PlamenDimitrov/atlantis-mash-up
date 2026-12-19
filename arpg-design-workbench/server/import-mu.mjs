// MU Immortal: heroes, skills, items and talent nodes from the decompiled client's config tables
// ("real game code/MU Immortal client lua/config/data"). Reads the Lua tables directly (no Lua run).
// Replaces the heroes, skills, items and talent nodes of the "MU Immortal" game. PvP modes and the
// game row are kept. Usage (from arpg-design-workbench): node server/import-mu.mjs
//
// Choices made here (the client data does not state them):
// - Hero = one of the 8 careers in cfg_character_create. Primary attribute = the largest starting stat.
// - Talent nodes: career from the node id (id / 10000) when the entry has no career field. Each
//   masterSkillGroup is a chain: nodes are linked in masterSkillLevel order. Layout is a generated grid,
//   because the client's own tree layout is not in the config files.
// - Skill's hero: the career of the talent node that references it (cfg_masterskill_detail.skill).
// - Items: hero = career when it is one of the 8 careers; other career codes are kept as text in options.
// - No icons: the client copy has no image files, only Lua and text.
import { existsSync, readFileSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { openDb } from './db.mjs';
import { readLuaList } from './import/lua-table.mjs';

const here = path.dirname(fileURLToPath(import.meta.url));
const dbFile = process.env.WORKBENCH_DB || path.join(here, 'data', 'workbench.db');
const dataDir = path.join(here, '..', 'real game code', 'MU Immortal client lua', 'config', 'data');
const GAME_NAME = 'MU Immortal';
const ATTR = { liliang: 'STR', minjie: 'AGI', tili: 'VIT', zhili: 'INT', tongshuai: 'UNI' };

// Client names can carry wrapping quotes ('Name''s') and a leading "$-N" placeholder. Clean them for display.
function cleanName(v) {
  let t = String(v ?? '').trim();
  if (t.length > 1 && t.startsWith("'") && t.endsWith("'")) t = t.slice(1, -1);
  t = t.replace(/''/g, "'").replace(/^\$-?\d+\s*/, '');
  return t.trim();
}

function load(file) {
  const full = path.join(dataDir, file);
  if (!existsSync(full)) throw new Error(`Missing ${full}`);
  const { items, skipped } = readLuaList(readFileSync(full, 'utf8'));
  if (skipped) throw new Error(`${file}: ${skipped} entries could not be read`);
  return items;
}

const careers = load('cfg_character_create.lua');
const masterskill = load('cfg_masterskill_detail.lua');
const skills = load('cfg_skill_skill.lua');
const items = load('cfg_item_item.lua');

const careerIds = new Set(careers.map(c => String(c.id)));
const careerOf = m => (m.career !== undefined ? String(m.career) : String(Math.floor(m.id / 10000)));

// Primary attribute: the largest starting stat, first one wins a tie.
function primaryOf(att) {
  const parts = String(att || '').split('&').map(p => p.split('#'));
  let best = null;
  for (const [key, val] of parts) {
    const n = Number(val);
    if (best === null || n > best.n) best = { key, n };
  }
  return ATTR[best?.key] ?? 'STR';
}

const db = openDb(dbFile);
const game = db.prepare('SELECT * FROM games WHERE name = ?').get(GAME_NAME);
if (!game) throw new Error(`No game named "${GAME_NAME}". Add it first.`);
const gid = game.id;
const now = new Date().toISOString();

db.exec('BEGIN;');
try {
  db.prepare('DELETE FROM talent_connections WHERE game_id = ?').run(gid);
  db.prepare('DELETE FROM talent_nodes WHERE game_id = ?').run(gid);
  db.prepare('DELETE FROM items WHERE game_id = ?').run(gid);
  db.prepare('DELETE FROM skills WHERE game_id = ?').run(gid);
  db.prepare('DELETE FROM heroes WHERE game_id = ?').run(gid);

  // 1. Heroes: the 8 careers.
  const heroIdByCareer = new Map();
  const insHero = db.prepare('INSERT INTO heroes (game_id, name, hero_class, description, primary_attribute, updated_at) VALUES (?, ?, ?, ?, ?, ?)');
  for (const c of careers) {
    const r = insHero.run(gid, c.name_en.trim(), c.name_en.trim(), c.description_en || '', primaryOf(c.attCount), now);
    heroIdByCareer.set(String(c.id), Number(r.lastInsertRowid));
  }

  // 2. Talent nodes: one per masterskill entry, chained inside each group.
  const skillById = new Map(skills.map(s => [s.id, s]));
  const nameOfSkillGroup = new Map();
  for (const s of skills) if (!nameOfSkillGroup.has(s.groupId) && cleanName(s.name_en)) nameOfSkillGroup.set(s.groupId, cleanName(s.name_en));
  const careerOfSkillGroup = new Map();
  const insNode = db.prepare(`INSERT INTO talent_nodes (game_id, hero_class, node_id, name, description, x, y, type, stat_modifiers, is_starting, updated_at)
                              VALUES (?, ?, ?, ?, ?, ?, ?, 'normal', '[]', 0, ?)`);
  const insLink = db.prepare('INSERT INTO talent_connections (game_id, hero_class, from_node, to_node, updated_at) VALUES (?, ?, ?, ?, ?)');
  const byCareer = new Map();
  for (const m of masterskill) {
    const c = careerOf(m);
    if (!careerIds.has(c)) continue;
    if (!byCareer.has(c)) byCareer.set(c, []);
    byCareer.get(c).push(m);
  }
  let nodes = 0, links = 0;
  for (const c of careers) {
    const key = String(c.id);
    const list = (byCareer.get(key) || []).slice().sort((a, b) => a.masterSkillGroup - b.masterSkillGroup || (a.masterSkillLevel ?? 1) - (b.masterSkillLevel ?? 1) || a.id - b.id);
    const groups = [...new Set(list.map(m => m.masterSkillGroup))];
    const groupIndex = new Map(groups.map((g, i) => [g, i]));
    const className = c.name_en.trim();
    // Layout: each skill group is a block. Its nodes run left to right in level order and wrap every WRAP
    // nodes. Blocks are packed in shelves about MAX_ROW_W wide. Spacing keeps boxes (14 units) and names apart.
    const WRAP = 12, STEP_X = 110, STEP_Y = 44, GAP = 60, MAX_ROW_W = 3200;
    const groupSize = new Map();
    for (const m of list) groupSize.set(m.masterSkillGroup, (groupSize.get(m.masterSkillGroup) || 0) + 1);
    const blockPos = new Map();
    let bx = 0, by = 0, rowH = 0;
    for (const g of groups) {
      const n = groupSize.get(g);
      const w = Math.min(n, WRAP) * STEP_X, h = Math.ceil(n / WRAP) * STEP_Y;
      if (bx > 0 && bx + w > MAX_ROW_W) { bx = 0; by += rowH + GAP; rowH = 0; }
      blockPos.set(g, { x: bx, y: by });
      bx += w + GAP;
      rowH = Math.max(rowH, h);
    }
    const posInGroup = new Map();
    const prevInGroup = new Map();
    list.forEach(m => {
      const k = posInGroup.get(m.masterSkillGroup) ?? 0;
      posInGroup.set(m.masterSkillGroup, k + 1);
      const p = blockPos.get(m.masterSkillGroup);
      const x = p.x + (k % WRAP) * STEP_X, y = p.y + Math.floor(k / WRAP) * STEP_Y;
      const skill = skillById.get(m.skill);
      const name = (skill && cleanName(skill.name_en)) || `Mastery ${m.masterSkillGroup}`;
      const desc = `Max level ${m.maxLevel ?? '?'}${m.maxLevelLearn ? `, learnable to ${m.maxLevelLearn}` : ''}. Talent type ${m.talentType ?? '?'}.`;
      const nodeId = 'mu-' + m.id;
      insNode.run(gid, className, nodeId, name, desc, x, y, now);
      nodes++;
      const prev = prevInGroup.get(m.masterSkillGroup);
      if (prev) { insLink.run(gid, className, prev, nodeId, now); links++; }
      prevInGroup.set(m.masterSkillGroup, nodeId);
      if (skill) careerOfSkillGroup.set(skill.groupId, key);
    });
  }

  // 3. Skills: one per skill group. Hero = career of the talent node that uses it.
  const insSkill = db.prepare('INSERT INTO skills (game_id, hero_id, name, description, icon_url, source_url, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?)');
  let skillCount = 0;
  const seenGroup = new Set();
  for (const s of skills) {
    if (seenGroup.has(s.groupId)) continue;
    seenGroup.add(s.groupId);
    const parts = [];
    if (s.minDamage || s.maxDamage) parts.push(`Damage ${s.minDamage ?? 0}–${s.maxDamage ?? 0}`);
    if (s.cdTime) parts.push(`Cooldown ${s.cdTime}s`);
    if (s.needLevel) parts.push(`Needs level ${s.needLevel}`);
    if (s.releaseDistance) parts.push(`Range ${s.releaseDistance}`);
    const career = careerOfSkillGroup.get(s.groupId);
    insSkill.run(gid, career ? heroIdByCareer.get(career) : null, nameOfSkillGroup.get(s.groupId) || cleanName(s.name_en) || `Skill ${s.id}`,parts.join(' · ') || 'Client skill (no stats in config).', '', '', now);
    skillCount++;
  }

  // 4. Items with a name.
  const insItem = db.prepare('INSERT INTO items (game_id, hero_id, name, description, dmg_min, dmg_max, options, updated_at) VALUES (?, ?, ?, ?, 0, 0, ?, ?)');
  let itemCount = 0;
  for (const it of items) {
    if (!cleanName(it.name_en)) continue;
    const career = it.career ? String(it.career) : '';
    const hero = careerIds.has(career) ? heroIdByCareer.get(career) : null;
    const opts = [`Quality: ${it.quality ?? 0}`, `Item type: ${it.type ?? '?'}/${it.subType ?? '?'}`];
    if (it.needLevel) opts.push(`Needs level: ${it.needLevel}`);
    if (career && !hero) opts.push(`Career code: ${career}`);
    insItem.run(gid, hero, cleanName(it.name_en),`Client item id ${it.id}.`, opts.join('\n'), now);
    itemCount++;
  }

  db.exec('COMMIT;');
  console.log(`MU Immortal: ${careers.length} heroes, ${skillCount} skills, ${itemCount} items, ${nodes} talent nodes, ${links} talent links.`);
} catch (e) {
  db.exec('ROLLBACK;');
  console.error(e.message);
  process.exit(1);
}
