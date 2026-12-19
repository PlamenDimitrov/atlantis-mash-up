// Embedded SQLite (node:sqlite): schema, migration and first-run seed. Shared by the API and the importers.
import { mkdirSync } from 'node:fs';
import path from 'node:path';
import { DatabaseSync } from 'node:sqlite';

export const STATUSES = ['not researched', 'researched', 'user-edited'];
export const ATTRIBUTES = ['STR', 'AGI', 'DEX', 'VIT', 'INT', 'UNI'];

const HEROES_SQL = `CREATE TABLE heroes (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  game_id INTEGER NOT NULL REFERENCES games(id) ON DELETE CASCADE,
  name TEXT NOT NULL,
  hero_class TEXT NOT NULL DEFAULT '',
  description TEXT NOT NULL DEFAULT '',
  primary_attribute TEXT NOT NULL DEFAULT 'STR' CHECK (primary_attribute IN ('STR', 'AGI', 'DEX', 'VIT', 'INT', 'UNI')),
  updated_at TEXT NOT NULL
)`;

export function openDb(file) {
  mkdirSync(path.dirname(file), { recursive: true });
  const db = new DatabaseSync(file);
  db.exec('PRAGMA foreign_keys = ON;');
  db.exec(`
CREATE TABLE IF NOT EXISTS games (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL,
  link TEXT NOT NULL DEFAULT '',
  platforms TEXT NOT NULL DEFAULT '[]',
  release_year INTEGER,
  status TEXT NOT NULL DEFAULT 'not researched' CHECK (status IN ('not researched', 'researched', 'user-edited')),
  notes TEXT NOT NULL DEFAULT '',
  updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS items (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  game_id INTEGER NOT NULL REFERENCES games(id) ON DELETE CASCADE,
  hero_id INTEGER REFERENCES heroes(id) ON DELETE SET NULL,
  name TEXT NOT NULL,
  description TEXT NOT NULL DEFAULT '',
  dmg_min INTEGER NOT NULL DEFAULT 0,
  dmg_max INTEGER NOT NULL DEFAULT 0,
  options TEXT NOT NULL DEFAULT '',
  updated_at TEXT NOT NULL,
  CHECK (dmg_min >= 0 AND dmg_min <= dmg_max)
);
CREATE TABLE IF NOT EXISTS skills (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  game_id INTEGER NOT NULL REFERENCES games(id) ON DELETE CASCADE,
  hero_id INTEGER REFERENCES heroes(id) ON DELETE SET NULL,
  name TEXT NOT NULL,
  description TEXT NOT NULL DEFAULT '',
  updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS type_entries (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  game_id INTEGER NOT NULL REFERENCES games(id) ON DELETE CASCADE,
  group_name TEXT NOT NULL,
  name TEXT NOT NULL,
  description TEXT NOT NULL DEFAULT '',
  updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS pvp_modes (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  game_id INTEGER NOT NULL REFERENCES games(id) ON DELETE CASCADE,
  name TEXT NOT NULL,
  who_can_attack TEXT NOT NULL DEFAULT '',
  description TEXT NOT NULL DEFAULT '',
  source TEXT NOT NULL DEFAULT '',
  updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS stat_progress (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  game_id INTEGER NOT NULL REFERENCES games(id) ON DELETE CASCADE,
  hero_id INTEGER REFERENCES heroes(id) ON DELETE SET NULL,
  hero_class TEXT NOT NULL DEFAULT '',
  level INTEGER NOT NULL,
  stat_name TEXT NOT NULL,
  stat_value INTEGER NOT NULL DEFAULT 0,
  updated_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_stat_progress_game_class ON stat_progress (game_id, hero_class, level);

CREATE TABLE IF NOT EXISTS talent_nodes (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  game_id INTEGER NOT NULL REFERENCES games(id) ON DELETE CASCADE,
  hero_class TEXT NOT NULL DEFAULT '',
  node_id TEXT NOT NULL,
  name TEXT NOT NULL,
  description TEXT NOT NULL DEFAULT '',
  x REAL NOT NULL,
  y REAL NOT NULL,
  type TEXT NOT NULL DEFAULT 'normal',
  stat_modifiers TEXT NOT NULL DEFAULT '[]',
  is_starting BOOLEAN NOT NULL DEFAULT 0,
  updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS talent_connections (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  game_id INTEGER NOT NULL REFERENCES games(id) ON DELETE CASCADE,
  hero_class TEXT NOT NULL DEFAULT '',
  from_node TEXT NOT NULL,
  to_node TEXT NOT NULL,
  updated_at TEXT NOT NULL
);
`);

  const heroes = db.prepare("SELECT sql FROM sqlite_master WHERE type = 'table' AND name = 'heroes'").get();
  if (!heroes) {
    db.exec(HEROES_SQL + ';');
  } else if (!heroes.sql.includes("'UNI'")) {
    // Older database: rebuild heroes with the extra attribute (UNI). Rows are copied across unchanged.
    db.exec('PRAGMA foreign_keys = OFF;');
    db.exec('BEGIN;');
    try {
      db.exec(HEROES_SQL.replace('CREATE TABLE heroes', 'CREATE TABLE heroes_new') + ';');
      db.exec('INSERT INTO heroes_new SELECT * FROM heroes;');
      db.exec('DROP TABLE heroes;');
      db.exec('ALTER TABLE heroes_new RENAME TO heroes;');
      db.exec('COMMIT;');
    } catch (e) {
      db.exec('ROLLBACK;');
      throw e;
    } finally {
      db.exec('PRAGMA foreign_keys = ON;');
    }
  }

  // Skills: icon (thumbnail) and source page. Older databases get the columns added.
  const skillCols = db.prepare('PRAGMA table_info(skills)').all().map(c => c.name);
  if (!skillCols.includes('icon_url')) db.exec("ALTER TABLE skills ADD COLUMN icon_url TEXT NOT NULL DEFAULT ''");
  if (!skillCols.includes('source_url')) db.exec("ALTER TABLE skills ADD COLUMN source_url TEXT NOT NULL DEFAULT ''");

  // Indexes for the lookups every tab makes: "all rows of this game" and "this game's class/hero".
  db.exec(`
    CREATE INDEX IF NOT EXISTS idx_heroes_game ON heroes (game_id);
    CREATE INDEX IF NOT EXISTS idx_items_game ON items (game_id);
    CREATE INDEX IF NOT EXISTS idx_items_hero ON items (hero_id);
    CREATE INDEX IF NOT EXISTS idx_skills_game ON skills (game_id);
    CREATE INDEX IF NOT EXISTS idx_types_game ON type_entries (game_id);
    CREATE INDEX IF NOT EXISTS idx_pvp_game ON pvp_modes (game_id);
    CREATE INDEX IF NOT EXISTS idx_talent_nodes_game_class ON talent_nodes (game_id, hero_class, node_id);
    CREATE INDEX IF NOT EXISTS idx_talent_conn_game_class ON talent_connections (game_id, hero_class);
  `);

  // First run only: the three researched reference games. Their long research notes are not copied.
  if (db.prepare('SELECT COUNT(*) AS n FROM games').get().n === 0) {
    const now = new Date().toISOString();
    const seed = db.prepare('INSERT INTO games (name, link, platforms, release_year, status, notes, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?)');
    seed.run('Diablo II: Resurrected', 'https://diablo2.blizzard.com/', JSON.stringify(['PC', 'Console']), 2021, 'researched', '', now);
    seed.run('Path of Exile', 'https://www.pathofexile.com/', JSON.stringify(['PC', 'Console']), 2013, 'researched', '', now);
    seed.run('Diablo Immortal', 'https://diabloimmortal.blizzard.com/', JSON.stringify(['Mobile', 'PC']), 2022, 'researched', '', now);
  }
  return db;
}
