// ARPG Design Workbench API: embedded SQLite (node:sqlite), one file: data/workbench.db.
// Run from arpg-design-workbench/app: npm run api  (or: node server/server.mjs)
import http from 'node:http';
import { existsSync, readFileSync, statSync } from 'node:fs';
import { gzipSync } from 'node:zlib';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { ATTRIBUTES, STATUSES, openDb } from './db.mjs';

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, '..');
const dbFile = process.env.WORKBENCH_DB || path.join(here, 'data', 'workbench.db');
const port = Number(process.env.PORT) || 4310;
const staticDir = path.join(root, 'app', 'dist', 'app', 'browser');

const db = openDb(dbFile);

const q = {
  games: db.prepare('SELECT * FROM games ORDER BY name COLLATE NOCASE'),
  game: db.prepare('SELECT * FROM games WHERE id = ?'),
  insertGame: db.prepare('INSERT INTO games (name, link, platforms, release_year, status, notes, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?)'),
  updateGame: db.prepare('UPDATE games SET name = ?, link = ?, platforms = ?, release_year = ?, status = ?, notes = ?, updated_at = ? WHERE id = ?'),
  deleteGame: db.prepare('DELETE FROM games WHERE id = ?'),
  heroes: db.prepare('SELECT * FROM heroes WHERE game_id = ? ORDER BY name COLLATE NOCASE'),
  hero: db.prepare('SELECT * FROM heroes WHERE id = ?'),
  insertHero: db.prepare('INSERT INTO heroes (game_id, name, hero_class, description, primary_attribute, updated_at) VALUES (?, ?, ?, ?, ?, ?)'),
  updateHero: db.prepare('UPDATE heroes SET name = ?, hero_class = ?, description = ?, primary_attribute = ?, updated_at = ? WHERE id = ?'),
  deleteHero: db.prepare('DELETE FROM heroes WHERE id = ?'),
  items: db.prepare(`SELECT i.*, h.name AS hero_name FROM items i LEFT JOIN heroes h ON h.id = i.hero_id
                     WHERE i.game_id = ? ORDER BY i.name COLLATE NOCASE`),
  item: db.prepare('SELECT * FROM items WHERE id = ?'),
  insertItem: db.prepare('INSERT INTO items (game_id, hero_id, name, description, dmg_min, dmg_max, options, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)'),
  updateItem: db.prepare('UPDATE items SET hero_id = ?, name = ?, description = ?, dmg_min = ?, dmg_max = ?, options = ?, updated_at = ? WHERE id = ?'),
  deleteItem: db.prepare('DELETE FROM items WHERE id = ?'),
  skills: db.prepare(`SELECT s.*, h.name AS hero_name FROM skills s LEFT JOIN heroes h ON h.id = s.hero_id
                      WHERE s.game_id = ? ORDER BY s.unlock_level, s.tradeoff_choice, s.name COLLATE NOCASE`),
  skill: db.prepare('SELECT * FROM skills WHERE id = ?'),
  insertSkill: db.prepare(`INSERT INTO skills
    (game_id, hero_id, name, description, icon_url, source_url, unlock_level, skill_kind, role, tradeoff_choice, cooldown_sec, range_tiles, radius_tiles, max_rank, upgrade_cost, updated_at)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`),
  updateSkill: db.prepare(`UPDATE skills
    SET hero_id = ?, name = ?, description = ?, icon_url = ?, source_url = ?, unlock_level = ?, skill_kind = ?, role = ?, tradeoff_choice = ?, cooldown_sec = ?, range_tiles = ?, radius_tiles = ?, max_rank = ?, upgrade_cost = ?, updated_at = ?
    WHERE id = ?`),
  deleteSkill: db.prepare('DELETE FROM skills WHERE id = ?'),
  types: db.prepare('SELECT * FROM type_entries WHERE game_id = ? ORDER BY group_name COLLATE NOCASE, name COLLATE NOCASE'),
  type: db.prepare('SELECT * FROM type_entries WHERE id = ?'),
  insertType: db.prepare('INSERT INTO type_entries (game_id, group_name, name, description, updated_at) VALUES (?, ?, ?, ?, ?)'),
  updateType: db.prepare('UPDATE type_entries SET group_name = ?, name = ?, description = ?, updated_at = ? WHERE id = ?'),
  deleteType: db.prepare('DELETE FROM type_entries WHERE id = ?'),
  pvpModes: db.prepare('SELECT * FROM pvp_modes WHERE game_id = ? ORDER BY id'),
  pvpMode: db.prepare('SELECT * FROM pvp_modes WHERE id = ?'),
  insertPvpMode: db.prepare('INSERT INTO pvp_modes (game_id, name, who_can_attack, description, source, updated_at) VALUES (?, ?, ?, ?, ?, ?)'),
  updatePvpMode: db.prepare('UPDATE pvp_modes SET name = ?, who_can_attack = ?, description = ?, source = ?, updated_at = ? WHERE id = ?'),
  deletePvpMode: db.prepare('DELETE FROM pvp_modes WHERE id = ?'),
  statProgress: db.prepare('SELECT * FROM stat_progress WHERE game_id = ? ORDER BY hero_class COLLATE NOCASE, level, stat_name'),
  statProgressByClass: db.prepare('SELECT * FROM stat_progress WHERE game_id = ? AND hero_class = ? ORDER BY level, stat_name'),
  statProgressEntry: db.prepare('SELECT * FROM stat_progress WHERE id = ?'),
  insertStatProgress: db.prepare('INSERT INTO stat_progress (game_id, hero_id, hero_class, level, stat_name, stat_value, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?)'),
  updateStatProgress: db.prepare('UPDATE stat_progress SET hero_id = ?, hero_class = ?, level = ?, stat_name = ?, stat_value = ?, updated_at = ? WHERE id = ?'),
  deleteStatProgress: db.prepare('DELETE FROM stat_progress WHERE id = ?'),
  talentNodes: db.prepare('SELECT * FROM talent_nodes WHERE game_id = ? AND hero_class = ? ORDER BY node_id'),
  talentNode: db.prepare('SELECT * FROM talent_nodes WHERE id = ?'),
  talentNodesAll: db.prepare('SELECT * FROM talent_nodes WHERE game_id = ? ORDER BY hero_class, node_id'),
  talentConnections: db.prepare('SELECT * FROM talent_connections WHERE game_id = ? AND hero_class = ?'),
  talentConnectionsAll: db.prepare('SELECT * FROM talent_connections WHERE game_id = ?'),
  insertTalentNode: db.prepare('INSERT INTO talent_nodes (game_id, hero_class, node_id, name, description, x, y, type, stat_modifiers, is_starting, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)'),
  updateTalentNode: db.prepare('UPDATE talent_nodes SET hero_class = ?, node_id = ?, name = ?, description = ?, x = ?, y = ?, type = ?, stat_modifiers = ?, is_starting = ?, updated_at = ? WHERE id = ?'),
  deleteTalentNode: db.prepare('DELETE FROM talent_nodes WHERE id = ?'),
  talentConnection: db.prepare('SELECT * FROM talent_connections WHERE id = ?'),
  insertTalentConnection: db.prepare('INSERT INTO talent_connections (game_id, hero_class, from_node, to_node, updated_at) VALUES (?, ?, ?, ?, ?)'),
  deleteTalentConnection: db.prepare('DELETE FROM talent_connections WHERE id = ?'),
  deleteTalentConnectionsFor: db.prepare('DELETE FROM talent_connections WHERE game_id = ? AND hero_class = ?'),
  sections: db.prepare('SELECT * FROM game_sections WHERE game_id = ? ORDER BY sort_order, id'),
  section: db.prepare('SELECT * FROM game_sections WHERE id = ?'),
  insertSection: db.prepare('INSERT INTO game_sections (game_id, category, title, status, summary, content, sort_order, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)'),
  updateSection: db.prepare('UPDATE game_sections SET category = ?, title = ?, status = ?, summary = ?, content = ?, sort_order = ?, updated_at = ? WHERE id = ?'),
  deleteSection: db.prepare('DELETE FROM game_sections WHERE id = ?'),
  roadmap: db.prepare('SELECT * FROM roadmap_items WHERE game_id = ? ORDER BY phase_order, sort_order, id'),
  roadmapItem: db.prepare('SELECT * FROM roadmap_items WHERE id = ?'),
  insertRoadmap: db.prepare('INSERT INTO roadmap_items (game_id, phase, phase_order, title, description, done_when, status, steps, sort_order, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)'),
  updateRoadmap: db.prepare('UPDATE roadmap_items SET phase = ?, phase_order = ?, title = ?, description = ?, done_when = ?, status = ?, steps = ?, sort_order = ?, updated_at = ? WHERE id = ?'),
  deleteRoadmap: db.prepare('DELETE FROM roadmap_items WHERE id = ?'),
  todos: db.prepare("SELECT * FROM todo_items WHERE game_id = ? ORDER BY CASE status WHEN 'in-progress' THEN 0 WHEN 'new' THEN 1 WHEN 'decided' THEN 2 ELSE 3 END, CASE priority WHEN 'high' THEN 0 WHEN 'medium' THEN 1 ELSE 2 END, area COLLATE NOCASE, id"),
  todo: db.prepare('SELECT * FROM todo_items WHERE id = ?'),
  insertTodo: db.prepare('INSERT INTO todo_items (game_id, kind, area, title, details, priority, status, decision, source_doc, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)'),
  updateTodo: db.prepare('UPDATE todo_items SET kind = ?, area = ?, title = ?, details = ?, priority = ?, status = ?, decision = ?, source_doc = ?, updated_at = ? WHERE id = ?'),
  deleteTodo: db.prepare('DELETE FROM todo_items WHERE id = ?'),
  events: db.prepare('SELECT * FROM game_events WHERE game_id = ? ORDER BY id'),
  event: db.prepare('SELECT * FROM game_events WHERE id = ?'),
  insertEvent: db.prepare('INSERT INTO game_events (game_id, name, schedule, players, status, description, ai_proposal, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)'),
  updateEvent: db.prepare('UPDATE game_events SET name = ?, schedule = ?, players = ?, status = ?, description = ?, ai_proposal = ?, updated_at = ? WHERE id = ?'),
  deleteEvent: db.prepare('DELETE FROM game_events WHERE id = ?')
};

class Created {
  constructor(body) { this.body = body; }
}

class HttpError extends Error {
  constructor(status, errors) { super(Array.isArray(errors) ? errors.join(' ') : errors); this.status = status; this.errors = Array.isArray(errors) ? errors : [errors]; }
}

const nowIso = () => new Date().toISOString();

// ---- validation: returns clean values, pushes messages into errors ----
function text(v, max, field, errors, required = false) {
  if (v === null || v === undefined) v = '';
  if (typeof v !== 'string') { errors.push(`${field} must be text.`); return ''; }
  v = v.trim();
  if (required && !v) errors.push(`${field} is required.`);
  if (v.length > max) errors.push(`${field} must be ${max} characters or fewer.`);
  return v;
}

function whole(v, field, errors, min, max) {
  const n = typeof v === 'string' && v.trim() !== '' ? Number(v) : v;
  if (!Number.isInteger(n) || n < min || n > max) { errors.push(`${field} must be a whole number from ${min} to ${max}.`); return min; }
  return n;
}

function gameInput(b, errors) {
  const name = text(b.name, 120, 'Name', errors, true);
  const link = text(b.link, 300, 'Link', errors);
  if (link && !/^https?:\/\/\S+$/i.test(link)) errors.push('Link must start with http:// or https://');
  if (b.platforms !== undefined && b.platforms !== null && !Array.isArray(b.platforms)) errors.push('Platforms must be a list.');
  const platforms = Array.isArray(b.platforms) ? b.platforms.map(x => String(x).trim()).filter(Boolean) : [];
  const year = b.releaseYear === null || b.releaseYear === undefined || b.releaseYear === '' ? null : Number(b.releaseYear);
  if (year !== null && !(Number.isInteger(year) && year >= 1970 && year <= 2100)) errors.push('Release year must be a whole year between 1970 and 2100.');
  const status = b.status ?? 'not researched';
  if (!STATUSES.includes(status)) errors.push('Status is not valid.');
  const notes = text(b.notes, 20000, 'Notes', errors);
  return { name, link, platforms: JSON.stringify(platforms), year, status, notes };
}

function heroInput(b, errors) {
  const name = text(b.name, 120, 'Name', errors, true);
  const heroClass = text(b.heroClass, 200, 'Class', errors);
  const description = text(b.description, 4000, 'Description', errors);
  const attr = b.primaryAttribute ?? 'STR';
  if (!ATTRIBUTES.includes(attr)) errors.push('Primary attribute must be one of ' + ATTRIBUTES.join(', ') + '.');
  return { name, heroClass, description, attr };
}

// Optional hero link: must be empty or a hero of the same game.
function heroLink(value, gameId, errors) {
  if (value === null || value === undefined || value === '') return null;
  const heroId = Number(value);
  const hero = Number.isInteger(heroId) ? q.hero.get(heroId) : undefined;
  if (!hero || hero.game_id !== gameId) { errors.push('Hero must be a hero of the same game.'); return null; }
  return heroId;
}

function itemInput(b, gameId, errors) {
  const name = text(b.name, 120, 'Name', errors, true);
  const description = text(b.description, 4000, 'Description', errors);
  const options = text(b.options, 4000, 'Options', errors);
  const dmgMin = whole(b.dmgMin ?? 0, 'Damage min', errors, 0, 10000000);
  const dmgMax = whole(b.dmgMax ?? 0, 'Damage max', errors, 0, 10000000);
  if (dmgMin > dmgMax) errors.push('Damage min cannot be greater than damage max.');
  const heroId = heroLink(b.heroId, gameId, errors);
  return { name, description, options, dmgMin, dmgMax, heroId };
}

function skillInput(b, gameId, errors) {
  const name = text(b.name, 120, 'Name', errors, true);
  const description = text(b.description, 8000, 'Description', errors);
  const heroId = heroLink(b.heroId, gameId, errors);
  // Missing fields stay undefined, so an edit from the form keeps the stored icon and source.
  const iconUrl = b.iconUrl === undefined ? undefined : text(b.iconUrl, 500, 'Icon URL', errors);
  const sourceUrl = b.sourceUrl === undefined ? undefined : text(b.sourceUrl, 500, 'Source URL', errors);
  const unlockLevel = whole(b.unlockLevel ?? 1, 'Unlock level', errors, 1, 9999);
  const skillKind = text(b.skillKind ?? 'active', 24, 'Kind', errors) || 'active';
  const role = text(b.role ?? 'offensive', 32, 'Role', errors) || 'offensive';
  const tradeoffChoice = text(b.tradeoffChoice ?? '', 24, 'Tradeoff', errors);
  const cooldownSec = Number.isFinite(Number(b.cooldownSec)) && Number(b.cooldownSec) >= 0 ? Number(b.cooldownSec) : 0;
  const rangeTiles = Number.isFinite(Number(b.rangeTiles)) && Number(b.rangeTiles) >= 0 ? Number(b.rangeTiles) : 0;
  const radiusTiles = Number.isFinite(Number(b.radiusTiles)) && Number(b.radiusTiles) >= 0 ? Number(b.radiusTiles) : 0;
  const maxRank = whole(b.maxRank ?? 10, 'Max rank', errors, 1, 100);
  const upgradeCost = text(b.upgradeCost ?? '', 240, 'Upgrade cost', errors);
  return { name, description, heroId, iconUrl, sourceUrl, unlockLevel, skillKind, role, tradeoffChoice, cooldownSec, rangeTiles, radiusTiles, maxRank, upgradeCost };
}

function typeInput(b, errors) {
  const group = text(b.group, 60, 'Group', errors, true);
  const name = text(b.name, 120, 'Name', errors, true);
  const description = text(b.description, 4000, 'Description', errors);
  return { group, name, description };
}

function pvpInput(b, errors) {
  const name = text(b.name, 80, 'Mode', errors, true);
  const whoCanAttack = text(b.whoCanAttack, 500, 'Who can attack', errors);
  const description = text(b.description, 4000, 'Description', errors);
  const source = text(b.source, 500, 'Source', errors);
  return { name, whoCanAttack, description, source };
}

function statProgressInput(b, gameId, errors) {
  const heroId = b.heroId !== null && b.heroId !== undefined && b.heroId !== '' ? Number(b.heroId) : null;
  if (heroId !== null) {
    const hero = Number.isInteger(heroId) ? q.hero.get(heroId) : undefined;
    if (!hero || hero.game_id !== gameId) errors.push('Hero must be a hero of the same game.');
  }
  const heroClass = text(b.heroClass, 80, 'Class', errors);
  const level = whole(b.level, 'Level', errors, 1, 9999);
  const statName = text(b.statName, 80, 'Stat Name', errors, true);
  const statValue = whole(b.statValue, 'Stat Value', errors, 0, 1000000);
  return { heroId, heroClass, level, statName, statValue };
}

function talentNodeInput(b, errors) {
  const nodeId = text(b.nodeId, 40, 'Node ID', errors, true);
  const name = text(b.name, 120, 'Name', errors, true);
  const description = text(b.description, 4000, 'Description', errors);
  const x = b.x !== undefined && b.x !== null ? Number(b.x) : 0;
  const y = b.y !== undefined && b.y !== null ? Number(b.y) : 0;
  if (!Number.isFinite(x)) errors.push('X must be a number.');
  if (!Number.isFinite(y)) errors.push('Y must be a number.');
  const type = text(b.type, 20, 'Type', errors);
  if (!['normal', 'notable', 'keystone', 'starting', 'ascendancy', 'jewel'].includes(type)) errors.push('Type must be normal, notable, keystone, starting, ascendancy, or jewel.');
  let statModifiers = [];
  if (Array.isArray(b.statModifiers)) {
    statModifiers = b.statModifiers;
  } else if (typeof b.statModifiers === 'string' && b.statModifiers.trim()) {
    try { statModifiers = JSON.parse(b.statModifiers); } catch { errors.push('Stat modifiers must be valid JSON array.'); }
  }
  if (!Array.isArray(statModifiers)) errors.push('Stat modifiers must be a list.');
  const isStarting = b.isStarting === true || b.isStarting === 'true' ? 1 : 0;
  return { nodeId, name, description, x, y, type, statModifiers: JSON.stringify(statModifiers), isStarting };
}

function talentConnectionInput(b, errors) {
  const fromNode = text(b.fromNode, 40, 'From Node', errors, true);
  const toNode = text(b.toNode, 40, 'To Node', errors, true);
  return { fromNode, toNode };
}

function sectionInput(b, errors) {
  const category = text(b.category, 80, 'Category', errors) || 'General';
  const title = text(b.title, 160, 'Title', errors, true);
  const status = text(b.status, 20, 'Status', errors) || 'planned';
  if (!['built', 'in-progress', 'planned', 'decided'].includes(status)) errors.push('Status must be built, in-progress, planned, or decided.');
  const summary = text(b.summary, 2000, 'Summary', errors);
  let content = [];
  if (Array.isArray(b.content)) content = b.content;
  else if (typeof b.content === 'string' && b.content.trim()) {
    try { content = JSON.parse(b.content); } catch { content = b.content.split('\n').map(x => x.trim()).filter(Boolean); }
  }
  const sortOrder = whole(b.sortOrder ?? 0, 'Sort order', errors, 0, 10000);
  return { category, title, status, summary, content: JSON.stringify(content), sortOrder };
}

function roadmapInput(b, errors) {
  const phase = text(b.phase, 120, 'Phase', errors, true);
  const phaseOrder = whole(b.phaseOrder ?? 0, 'Phase order', errors, 0, 1000);
  const title = text(b.title, 160, 'Title', errors, true);
  const description = text(b.description, 4000, 'Description', errors);
  const doneWhen = text(b.doneWhen, 1000, 'Done when', errors);
  const status = text(b.status, 20, 'Status', errors) || 'planned';
  if (!['done', 'in-progress', 'planned'].includes(status)) errors.push('Status must be done, in-progress, or planned.');
  let steps = [];
  if (Array.isArray(b.steps)) {
    steps = b.steps.map(s => ({ text: String(s?.text ?? '').trim(), done: !!s?.done, note: s?.note ? String(s.note).trim() : '' })).filter(s => s.text);
  }
  const sortOrder = whole(b.sortOrder ?? 0, 'Sort order', errors, 0, 10000);
  return { phase, phaseOrder, title, description, doneWhen, status, steps: JSON.stringify(steps), sortOrder };
}

function todoInput(b, errors) {
  const kind = text(b.kind, 20, 'Kind', errors) || 'todo';
  if (!['todo', 'question', 'bug'].includes(kind)) errors.push('Kind must be todo, question, or bug.');
  const area = text(b.area, 80, 'Area', errors) || 'General';
  const title = text(b.title, 200, 'Title', errors, true);
  const details = text(b.details, 4000, 'Details', errors);
  const priority = text(b.priority, 20, 'Priority', errors) || 'medium';
  if (!['high', 'medium', 'low'].includes(priority)) errors.push('Priority must be high, medium, or low.');
  const status = text(b.status, 20, 'Status', errors) || 'new';
  if (!['new', 'in-progress', 'decided', 'done'].includes(status)) errors.push('Status must be new, in-progress, decided, or done.');
  const decision = text(b.decision, 2000, 'Decision', errors);
  const sourceDoc = text(b.sourceDoc, 200, 'Source doc', errors);
  return { kind, area, title, details, priority, status, decision, sourceDoc };
}

function eventInput(b, errors) {
  const name = text(b.name, 140, 'Name', errors, true);
  const schedule = text(b.schedule, 160, 'Schedule', errors);
  const players = text(b.players, 120, 'Players', errors);
  const status = text(b.status, 24, 'Status', errors) || 'to-be-discussed';
  if (!['to-be-discussed', 'planned', 'in-progress', 'built'].includes(status)) errors.push('Status must be to-be-discussed, planned, in-progress, or built.');
  const description = text(b.description, 8000, 'Description', errors);
  const aiProposal = text(b.aiProposal, 8000, 'AI Proposal', errors);
  return { name, schedule, players, status, description, aiProposal };
}

// ---- row to API shape ----
const safeJson = (s, fallback) => { try { return JSON.parse(s); } catch { return fallback; } };
const gameOut = r => ({ id: r.id, name: r.name, link: r.link, platforms: JSON.parse(r.platforms), releaseYear: r.release_year, status: r.status, notes: r.notes, lastUpdated: r.updated_at });
const heroOut = r => ({ id: r.id, gameId: r.game_id, name: r.name, heroClass: r.hero_class, description: r.description, primaryAttribute: r.primary_attribute, lastUpdated: r.updated_at });
const itemOut = r => ({ id: r.id, gameId: r.game_id, heroId: r.hero_id, heroName: r.hero_name ?? null, name: r.name, description: r.description, dmgMin: r.dmg_min, dmgMax: r.dmg_max, options: r.options, lastUpdated: r.updated_at });
const skillOut = r => ({
  id: r.id, gameId: r.game_id, heroId: r.hero_id, heroName: r.hero_name ?? null, name: r.name,
  description: r.description, iconUrl: r.icon_url ?? '', sourceUrl: r.source_url ?? '',
  unlockLevel: r.unlock_level ?? 1, skillKind: r.skill_kind ?? 'active', role: r.role ?? 'offensive',
  tradeoffChoice: r.tradeoff_choice ?? '', cooldownSec: r.cooldown_sec ?? 0,
  rangeTiles: r.range_tiles ?? 0, radiusTiles: r.radius_tiles ?? 0,
  maxRank: r.max_rank ?? 10, upgradeCost: r.upgrade_cost ?? '', lastUpdated: r.updated_at
});
const typeOut = r => ({ id: r.id, gameId: r.game_id, group: r.group_name, name: r.name, description: r.description, lastUpdated: r.updated_at });
const pvpOut = r => ({ id: r.id, gameId: r.game_id, name: r.name, whoCanAttack: r.who_can_attack, description: r.description, source: r.source, lastUpdated: r.updated_at });
const statProgressOut = r => ({ id: r.id, gameId: r.game_id, heroId: r.hero_id, heroClass: r.hero_class, level: r.level, statName: r.stat_name, statValue: r.stat_value, lastUpdated: r.updated_at });
const talentNodeOut = r => ({ id: r.id, gameId: r.game_id, heroClass: r.hero_class, nodeId: r.node_id, name: r.name, description: r.description, x: r.x, y: r.y, type: r.type, statModifiers: JSON.parse(r.stat_modifiers || '[]'), isStarting: !!r.is_starting, lastUpdated: r.updated_at });
const talentConnectionOut = r => ({ id: r.id, gameId: r.game_id, heroClass: r.hero_class, fromNode: r.from_node, toNode: r.to_node, lastUpdated: r.updated_at });
const sectionOut = r => ({ id: r.id, gameId: r.game_id, category: r.category, title: r.title, status: r.status, summary: r.summary, content: safeJson(r.content, []), sortOrder: r.sort_order, lastUpdated: r.updated_at });
const roadmapOut = r => ({ id: r.id, gameId: r.game_id, phase: r.phase, phaseOrder: r.phase_order, title: r.title, description: r.description, doneWhen: r.done_when, status: r.status, steps: safeJson(r.steps, []), sortOrder: r.sort_order, lastUpdated: r.updated_at });
const todoOut = r => ({ id: r.id, gameId: r.game_id, kind: r.kind, area: r.area, title: r.title, details: r.details, priority: r.priority, status: r.status, decision: r.decision, sourceDoc: r.source_doc, lastUpdated: r.updated_at });
const eventOut = r => ({ id: r.id, gameId: r.game_id, name: r.name, schedule: r.schedule, players: r.players, status: r.status, description: r.description, aiProposal: r.ai_proposal, lastUpdated: r.updated_at });

function mustGame(id) {
  const g = q.game.get(id);
  if (!g) throw new HttpError(404, 'Game not found.');
  return g;
}

function mustRow(stmt, id, what) {
  const r = stmt.get(id);
  if (!r) throw new HttpError(404, what + ' not found.');
  return r;
}

function invalid(errors) {
  if (errors.length) throw new HttpError(400, errors);
}

// ---- API ----
// One page of a game's items, with search (name, options, description) and an optional hero filter.
// hero = a hero id, or "none" for items without a hero. size is 10 to 200; page starts at 0.
function itemsPage(gameId, qs) {
  mustGame(gameId);
  const size = Math.min(Math.max(parseInt(qs.size, 10) || 50, 10), 200);
  const page = Math.max(parseInt(qs.page, 10) || 0, 0);
  const where = ['i.game_id = ?'];
  const args = [gameId];
  const term = String(qs.q || '').trim().slice(0, 120);
  if (term) {
    const like = '%' + term.replace(/[\\%_]/g, c => '\\' + c) + '%';
    where.push("(i.name LIKE ? ESCAPE '\\' OR i.options LIKE ? ESCAPE '\\' OR i.description LIKE ? ESCAPE '\\')");
    args.push(like, like, like);
  }
  if (qs.hero === 'none') where.push('i.hero_id IS NULL');
  else if (qs.hero && /^\d+$/.test(qs.hero)) { where.push('i.hero_id = ?'); args.push(Number(qs.hero)); }
  const whereSql = where.join(' AND ');
  const total = db.prepare(`SELECT COUNT(*) AS n FROM items i WHERE ${whereSql}`).get(...args).n;
  const rows = db.prepare(`SELECT i.*, h.name AS hero_name FROM items i LEFT JOIN heroes h ON h.id = i.hero_id
                           WHERE ${whereSql} ORDER BY i.name COLLATE NOCASE, i.id LIMIT ? OFFSET ?`)
    .all(...args, size, page * size);
  return { total, page, size, items: rows.map(itemOut) };
}

function api(method, parts, body) {
  const [kind, rawId, sub] = parts;
  const id = rawId === undefined ? null : Number(rawId);
  if (rawId !== undefined && !Number.isInteger(id)) throw new HttpError(404, 'Not found.');

  if (kind === 'games' && id === null) {
    if (method === 'GET') return q.games.all().map(gameOut);
    if (method === 'POST') {
      const errors = [], v = gameInput(body, errors); invalid(errors);
      const r = q.insertGame.run(v.name, v.link, v.platforms, v.year, v.status, v.notes, nowIso());
      return new Created(gameOut(q.game.get(Number(r.lastInsertRowid))));
    }
  }

  if (kind === 'games' && sub === 'copy' && method === 'POST') {
    const src = mustGame(id);
    const now = nowIso();
    db.exec('BEGIN');
    try {
      const r = q.insertGame.run(src.name + ' (copy)', src.link, src.platforms, src.release_year, src.status, src.notes, now);
      const newId = Number(r.lastInsertRowid);
      const heroMap = new Map();
      for (const h of q.heroes.all(id)) {
        const hr = q.insertHero.run(newId, h.name, h.hero_class, h.description, h.primary_attribute, now);
        heroMap.set(h.id, Number(hr.lastInsertRowid));
      }
      for (const i of q.items.all(id)) {
        q.insertItem.run(newId, i.hero_id === null ? null : heroMap.get(i.hero_id) ?? null, i.name, i.description, i.dmg_min, i.dmg_max, i.options, now);
      }
      for (const s of q.skills.all(id)) {
        q.insertSkill.run(newId, s.hero_id === null ? null : heroMap.get(s.hero_id) ?? null, s.name, s.description, s.icon_url, s.source_url, s.unlock_level ?? 1, s.skill_kind ?? 'active', s.role ?? 'offensive', s.tradeoff_choice ?? '', s.cooldown_sec ?? 0, s.range_tiles ?? 0, s.radius_tiles ?? 0, s.max_rank ?? 10, s.upgrade_cost ?? '', now);
      }
      for (const t of q.types.all(id)) {
        q.insertType.run(newId, t.group_name, t.name, t.description, now);
      }
      for (const m of q.pvpModes.all(id)) {
        q.insertPvpMode.run(newId, m.name, m.who_can_attack, m.description, m.source, now);
      }
      for (const s of q.sections.all(id)) {
        q.insertSection.run(newId, s.category, s.title, s.status, s.summary, s.content, s.sort_order, now);
      }
      for (const rm of q.roadmap.all(id)) {
        q.insertRoadmap.run(newId, rm.phase, rm.phase_order, rm.title, rm.description, rm.done_when, rm.status, rm.steps, rm.sort_order, now);
      }
      for (const td of q.todos.all(id)) {
        q.insertTodo.run(newId, td.kind, td.area, td.title, td.details, td.priority, td.status, td.decision, td.source_doc, now);
      }
      for (const ev of q.events.all(id)) {
        q.insertEvent.run(newId, ev.name, ev.schedule, ev.players, ev.status, ev.description, ev.ai_proposal, now);
      }
      db.exec('COMMIT');
      return new Created(gameOut(q.game.get(newId)));
    } catch (e) {
      db.exec('ROLLBACK');
      throw e;
    }
  }

  if (kind === 'games' && sub === undefined) {
    if (method === 'GET') return gameOut(mustGame(id));
    if (method === 'PUT') {
      mustGame(id);
      const errors = [], v = gameInput(body, errors); invalid(errors);
      q.updateGame.run(v.name, v.link, v.platforms, v.year, v.status, v.notes, nowIso(), id);
      return gameOut(q.game.get(id));
    }
    if (method === 'DELETE') { mustGame(id); q.deleteGame.run(id); return null; }
  }

  if (kind === 'games' && sub === 'summary' && method === 'GET') {
    mustGame(id);
    const count = tbl => db.prepare(`SELECT COUNT(*) AS n FROM ${tbl} WHERE game_id = ?`).get(id).n;
    const roadmapRows = q.roadmap.all(id);
    let stepsTotal = 0, stepsDone = 0;
    for (const r of roadmapRows) {
      for (const s of safeJson(r.steps, [])) { stepsTotal++; if (s.done) stepsDone++; }
    }
    const todos = q.todos.all(id);
    const isActive = t => t.status === 'new' || t.status === 'in-progress';
    return {
      heroes: count('heroes'),
      items: count('items'),
      skills: count('skills'),
      types: count('type_entries'),
      pvpModes: count('pvp_modes'),
      statProgress: count('stat_progress'),
      talentNodes: count('talent_nodes'),
      sections: count('game_sections'),
      roadmapTotal: roadmapRows.length,
      roadmapDone: roadmapRows.filter(r => r.status === 'done').length,
      stepsTotal,
      stepsDone,
      todosOpen: todos.filter(isActive).length,
      todosDone: todos.filter(t => !isActive(t)).length,
      questionsOpen: todos.filter(t => t.kind === 'question' && isActive(t)).length,
      bugsOpen: todos.filter(t => t.kind === 'bug' && isActive(t)).length
    };
  }

  if (kind === 'games' && sub === 'sections') {
    mustGame(id);
    if (method === 'GET') return q.sections.all(id).map(sectionOut);
    if (method === 'POST') {
      const errors = [], v = sectionInput(body, errors); invalid(errors);
      const r = q.insertSection.run(id, v.category, v.title, v.status, v.summary, v.content, v.sortOrder, nowIso());
      return new Created(sectionOut(q.section.get(Number(r.lastInsertRowid))));
    }
  }

  if (kind === 'sections' && sub === undefined) {
    const entry = mustRow(q.section, id, 'Section');
    if (method === 'GET') return sectionOut(entry);
    if (method === 'PUT') {
      const errors = [], v = sectionInput(body, errors); invalid(errors);
      q.updateSection.run(v.category, v.title, v.status, v.summary, v.content, v.sortOrder, nowIso(), id);
      return sectionOut(q.section.get(id));
    }
    if (method === 'DELETE') { q.deleteSection.run(id); return null; }
  }

  if (kind === 'games' && sub === 'roadmap') {
    mustGame(id);
    if (method === 'GET') return q.roadmap.all(id).map(roadmapOut);
    if (method === 'POST') {
      const errors = [], v = roadmapInput(body, errors); invalid(errors);
      const r = q.insertRoadmap.run(id, v.phase, v.phaseOrder, v.title, v.description, v.doneWhen, v.status, v.steps, v.sortOrder, nowIso());
      return new Created(roadmapOut(q.roadmapItem.get(Number(r.lastInsertRowid))));
    }
  }

  if (kind === 'roadmap' && sub === undefined) {
    const entry = mustRow(q.roadmapItem, id, 'Roadmap item');
    if (method === 'GET') return roadmapOut(entry);
    if (method === 'PUT') {
      const errors = [], v = roadmapInput(body, errors); invalid(errors);
      q.updateRoadmap.run(v.phase, v.phaseOrder, v.title, v.description, v.doneWhen, v.status, v.steps, v.sortOrder, nowIso(), id);
      return roadmapOut(q.roadmapItem.get(id));
    }
    if (method === 'DELETE') { q.deleteRoadmap.run(id); return null; }
  }

  if (kind === 'games' && sub === 'todos') {
    mustGame(id);
    if (method === 'GET') return q.todos.all(id).map(todoOut);
    if (method === 'POST') {
      const errors = [], v = todoInput(body, errors); invalid(errors);
      const r = q.insertTodo.run(id, v.kind, v.area, v.title, v.details, v.priority, v.status, v.decision, v.sourceDoc, nowIso());
      return new Created(todoOut(q.todo.get(Number(r.lastInsertRowid))));
    }
  }

  if (kind === 'todos' && sub === undefined) {
    const entry = mustRow(q.todo, id, 'TODO item');
    if (method === 'GET') return todoOut(entry);
    if (method === 'PUT') {
      const errors = [], v = todoInput(body, errors); invalid(errors);
      q.updateTodo.run(v.kind, v.area, v.title, v.details, v.priority, v.status, v.decision, v.sourceDoc, nowIso(), id);
      return todoOut(q.todo.get(id));
    }
    if (method === 'DELETE') { q.deleteTodo.run(id); return null; }
  }

  if (kind === 'games' && sub === 'events') {
    mustGame(id);
    if (method === 'GET') return q.events.all(id).map(eventOut);
    if (method === 'POST') {
      const errors = [], v = eventInput(body, errors); invalid(errors);
      const r = q.insertEvent.run(id, v.name, v.schedule, v.players, v.status, v.description, v.aiProposal, nowIso());
      return new Created(eventOut(q.event.get(Number(r.lastInsertRowid))));
    }
  }

  if (kind === 'events' && sub === undefined) {
    const entry = mustRow(q.event, id, 'Event');
    if (method === 'GET') return eventOut(entry);
    if (method === 'PUT') {
      const errors = [], v = eventInput(body, errors); invalid(errors);
      q.updateEvent.run(v.name, v.schedule, v.players, v.status, v.description, v.aiProposal, nowIso(), id);
      return eventOut(q.event.get(id));
    }
    if (method === 'DELETE') { q.deleteEvent.run(id); return null; }
  }

  if (kind === 'games' && sub === 'heroes') {
    mustGame(id);
    if (method === 'GET') return q.heroes.all(id).map(heroOut);
    if (method === 'POST') {
      const errors = [], v = heroInput(body, errors); invalid(errors);
      const r = q.insertHero.run(id, v.name, v.heroClass, v.description, v.attr, nowIso());
      return new Created(heroOut(q.hero.get(Number(r.lastInsertRowid))));
    }
  }

  if (kind === 'games' && sub === 'items' && parts[3] === 'page' && method === 'GET') {
    return itemsPage(id, body.__query || {});
  }

  if (kind === 'games' && sub === 'items') {
    mustGame(id);
    if (method === 'GET') return q.items.all(id).map(itemOut);
    if (method === 'POST') {
      const errors = [], v = itemInput(body, id, errors); invalid(errors);
      const r = q.insertItem.run(id, v.heroId, v.name, v.description, v.dmgMin, v.dmgMax, v.options, nowIso());
      return new Created(itemOut(q.items.all(id).find(x => x.id === Number(r.lastInsertRowid))));
    }
  }

  if (kind === 'games' && sub === 'skills') {
    mustGame(id);
    if (method === 'GET') return q.skills.all(id).map(skillOut);
    if (method === 'POST') {
      const errors = [], v = skillInput(body, id, errors); invalid(errors);
      const r = q.insertSkill.run(id, v.heroId, v.name, v.description, v.iconUrl ?? '', v.sourceUrl ?? '', v.unlockLevel, v.skillKind, v.role, v.tradeoffChoice, v.cooldownSec, v.rangeTiles, v.radiusTiles, v.maxRank, v.upgradeCost, nowIso());
      return new Created(skillOut(q.skills.all(id).find(x => x.id === Number(r.lastInsertRowid))));
    }
  }

  if (kind === 'games' && sub === 'types') {
    mustGame(id);
    if (method === 'GET') return q.types.all(id).map(typeOut);
    if (method === 'POST') {
      const errors = [], v = typeInput(body, errors); invalid(errors);
      const r = q.insertType.run(id, v.group, v.name, v.description, nowIso());
      return new Created(typeOut(q.type.get(Number(r.lastInsertRowid))));
    }
  }

  if (kind === 'games' && sub === 'stat-progress') {
    mustGame(id);
    if (method === 'GET') {
      const heroClass = body?.heroClass;
      if (heroClass) return q.statProgressByClass.all(id, heroClass).map(statProgressOut);
      return q.statProgress.all(id).map(statProgressOut);
    }
    if (method === 'POST') {
      const errors = [], v = statProgressInput(body, id, errors); invalid(errors);
      const r = q.insertStatProgress.run(id, v.heroId, v.heroClass, v.level, v.statName, v.statValue, nowIso());
      return new Created(statProgressOut(q.statProgressEntry.get(Number(r.lastInsertRowid))));
    }
  }

  if (kind === 'games' && sub === 'talent-nodes') {
    mustGame(id);
    const heroClass = body.heroClass;
    if (method === 'GET') return (heroClass ? q.talentNodes.all(id, heroClass) : q.talentNodesAll.all(id)).map(talentNodeOut);
    if (!heroClass) throw new HttpError(400, 'heroClass query parameter required.');
    if (method === 'POST') {
      const errors = [], v = talentNodeInput(body, errors); invalid(errors);
      const r = q.insertTalentNode.run(id, heroClass, v.nodeId, v.name, v.description, v.x, v.y, v.type, v.statModifiers, v.isStarting, nowIso());
      return new Created(talentNodeOut(q.talentNode.get(Number(r.lastInsertRowid))));
    }
  }

  if (kind === 'games' && sub === 'talent-connections') {
    mustGame(id);
    const heroClass = body.heroClass;
    if (method === 'GET') return (heroClass ? q.talentConnections.all(id, heroClass) : q.talentConnectionsAll.all(id)).map(talentConnectionOut);
    if (!heroClass) throw new HttpError(400, 'heroClass query parameter required.');
    if (method === 'POST') {
      const errors = [], v = talentConnectionInput(body, errors); invalid(errors);
      const r = q.insertTalentConnection.run(id, heroClass, v.fromNode, v.toNode, nowIso());
      return new Created(talentConnectionOut(q.talentConnection.get(Number(r.lastInsertRowid))));
    }
    if (method === 'DELETE') {
      q.deleteTalentConnectionsFor.run(id, heroClass);
      return null;
    }
  }

  if (kind === 'talent-connections' && sub === undefined && method === 'DELETE') {
    mustRow(q.talentConnection, id, 'Connection');
    q.deleteTalentConnection.run(id);
    return null;
  }

  if (kind === 'heroes' && sub === undefined) {
    const hero = mustRow(q.hero, id, 'Hero');
    if (method === 'GET') return heroOut(hero);
    if (method === 'PUT') {
      const errors = [], v = heroInput(body, errors); invalid(errors);
      q.updateHero.run(v.name, v.heroClass, v.description, v.attr, nowIso(), id);
      return heroOut(q.hero.get(id));
    }
    if (method === 'DELETE') { q.deleteHero.run(id); return null; }
  }

  if (kind === 'items' && sub === undefined) {
    const item = mustRow(q.item, id, 'Item');
    if (method === 'PUT') {
      const errors = [], v = itemInput(body, item.game_id, errors); invalid(errors);
      q.updateItem.run(v.heroId, v.name, v.description, v.dmgMin, v.dmgMax, v.options, nowIso(), id);
      return itemOut(q.items.all(item.game_id).find(x => x.id === id));
    }
    if (method === 'DELETE') { q.deleteItem.run(id); return null; }
  }

  if (kind === 'skills' && sub === undefined) {
    const skill = mustRow(q.skill, id, 'Skill');
    if (method === 'PUT') {
      const errors = [], v = skillInput(body, skill.game_id, errors); invalid(errors);
      q.updateSkill.run(v.heroId, v.name, v.description, v.iconUrl ?? skill.icon_url, v.sourceUrl ?? skill.source_url, v.unlockLevel, v.skillKind, v.role, v.tradeoffChoice, v.cooldownSec, v.rangeTiles, v.radiusTiles, v.maxRank, v.upgradeCost, nowIso(), id);
      return skillOut(q.skills.all(skill.game_id).find(x => x.id === id));
    }
    if (method === 'DELETE') { q.deleteSkill.run(id); return null; }
  }

  if (kind === 'games' && sub === 'pvp-modes') {
    mustGame(id);
    if (method === 'GET') return q.pvpModes.all(id).map(pvpOut);
    if (method === 'POST') {
      const errors = [], v = pvpInput(body, errors); invalid(errors);
      const r = q.insertPvpMode.run(id, v.name, v.whoCanAttack, v.description, v.source, nowIso());
      return new Created(pvpOut(q.pvpMode.get(Number(r.lastInsertRowid))));
    }
  }

  if (kind === 'pvp-modes' && sub === undefined) {
    const entry = mustRow(q.pvpMode, id, 'PvP mode');
    if (method === 'PUT') {
      const errors = [], v = pvpInput(body, errors); invalid(errors);
      q.updatePvpMode.run(v.name, v.whoCanAttack, v.description, v.source, nowIso(), id);
      return pvpOut(q.pvpMode.get(id));
    }
    if (method === 'DELETE') { q.deletePvpMode.run(id); return null; }
    if (method === 'GET') return pvpOut(entry);
  }

  if (kind === 'types' && sub === undefined) {
    const entry = mustRow(q.type, id, 'Type');
    if (method === 'PUT') {
      const errors = [], v = typeInput(body, errors); invalid(errors);
      q.updateType.run(v.group, v.name, v.description, nowIso(), id);
      return typeOut(q.type.get(id));
    }
    if (method === 'DELETE') { q.deleteType.run(id); return null; }
    if (method === 'GET') return typeOut(entry);
  }

  if (kind === 'stat-progress' && sub === undefined) {
    const entry = mustRow(q.statProgressEntry, id, 'Stat Progress');
    if (method === 'PUT') {
      const errors = [], v = statProgressInput(body, entry.game_id, errors); invalid(errors);
      q.updateStatProgress.run(v.heroId, v.heroClass, v.level, v.statName, v.statValue, nowIso(), id);
      return statProgressOut(q.statProgressEntry.get(id));
    }
    if (method === 'DELETE') { q.deleteStatProgress.run(id); return null; }
    if (method === 'GET') return statProgressOut(entry);
  }

  if (kind === 'talent-nodes' && sub === undefined) {
    const entry = mustRow(q.talentNode, id, 'Talent Node');
    if (method === 'PUT') {
      const errors = [], v = talentNodeInput(body, errors); invalid(errors);
      q.updateTalentNode.run(entry.hero_class, v.nodeId, v.name, v.description, v.x, v.y, v.type, v.statModifiers, v.isStarting, nowIso(), id);
      return talentNodeOut(q.talentNode.get(id));
    }
    if (method === 'DELETE') { q.deleteTalentNode.run(id); return null; }
    if (method === 'GET') return talentNodeOut(entry);
  }

  throw new HttpError(404, 'Not found.');
}

// ---- HTTP ----
const MIME = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.svg': 'image/svg+xml', '.json': 'application/json', '.ico': 'image/x-icon', '.png': 'image/png', '.txt': 'text/plain; charset=utf-8' };

// Large JSON (the talent tree, the Dota 2 items) is gzipped when the client accepts it.
function sendJson(res, status, body) {
  const text = body === null || body === undefined ? '' : JSON.stringify(body);
  const headers = { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store', vary: 'Accept-Encoding' };
  const acceptsGzip = String(res.req?.headers['accept-encoding'] || '').includes('gzip');
  if (acceptsGzip && text.length > 1024) {
    headers['content-encoding'] = 'gzip';
    res.writeHead(status, headers);
    res.end(gzipSync(text));
  } else {
    res.writeHead(status, headers);
    res.end(text);
  }
}

// Built app files are read once and reused until their modification time changes.
const staticCache = new Map();
function readStatic(file) {
  const mtimeMs = statSync(file).mtimeMs;
  const hit = staticCache.get(file);
  if (hit && hit.mtimeMs === mtimeMs) return hit.buf;
  const buf = readFileSync(file);
  staticCache.set(file, { mtimeMs, buf });
  return buf;
}

function serveStatic(res, pathname) {
  if (!existsSync(staticDir)) {
    res.writeHead(404, { 'content-type': 'text/plain; charset=utf-8' });
    res.end('The app is not built. Run "npm run build" in app/, or use "npm start" for the dev server.');
    return;
  }
  const rel = pathname === '/' ? 'index.html' : decodeURIComponent(pathname.slice(1));
  let file = path.join(staticDir, rel);
  if (!file.startsWith(staticDir)) { res.writeHead(403); res.end(); return; }
  if (!existsSync(file) || statSync(file).isDirectory()) file = path.join(staticDir, 'index.html');
  res.writeHead(200, { 'content-type': MIME[path.extname(file)] || 'application/octet-stream' });
  res.end(readStatic(file));
}

const handler = (req, res) => {
  const url = new URL(req.url, 'http://localhost');
  if (!url.pathname.startsWith('/api/')) return serveStatic(res, url.pathname);

  let raw = '';
  req.on('data', chunk => { raw += chunk; if (raw.length > 1000000) req.destroy(); });
  req.on('end', () => {
    try {
      let body = {};
      if (raw) {
        try { body = JSON.parse(raw); } catch { throw new HttpError(400, 'Request body is not valid JSON.'); }
      }
      if (typeof body !== 'object' || Array.isArray(body) || body === null) body = {};
      const parts = url.pathname.split('/').filter(Boolean).slice(1).map(decodeURIComponent);
      if (url.searchParams.has('heroClass')) body.heroClass = url.searchParams.get('heroClass');
      body.__query = Object.fromEntries(url.searchParams); // paging and search for the list routes
      const result = api(req.method, parts, body);
      if (result instanceof Created) sendJson(res, 201, result.body);
      else sendJson(res, result === null ? 204 : 200, result);
    } catch (e) {
      if (e instanceof HttpError) sendJson(res, e.status, { errors: e.errors });
      else { console.error(e); sendJson(res, 500, { errors: ['Server error. See the console.'] }); }
    }
  });
};

// Listen on both loopback addresses. Windows resolves "localhost" to ::1 first; when only 127.0.0.1
// was served, every "localhost" request waited about 200 ms for the fallback. Still local only.
for (const host of ['127.0.0.1', '::1']) {
  const server = http.createServer(handler);
  server.on('error', e => {
    if (host === '::1' && (e.code === 'EADDRNOTAVAIL' || e.code === 'EAFNOSUPPORT')) return;
    throw e;
  });
  server.listen(port, host, () => {
    console.log(`ARPG Design Workbench API on http://localhost:${port}  (listening on ${host}, database: ${dbFile})`);
  });
}
