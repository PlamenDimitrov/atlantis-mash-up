import { DatabaseSync } from 'node:sqlite';

const db = new DatabaseSync('data/workbench.db');
const now = new Date().toISOString();

// Update Dota 2 game entry
db.prepare('UPDATE games SET platforms = ?, release_year = ?, status = ?, notes = ?, updated_at = ? WHERE id = 5').run(
  JSON.stringify(['PC']),
  2013,
  'researched',
  'Dota 2 is a multiplayer online battle arena (MOBA) game developed by Valve. 128 heroes, 419+ items.',
  now
);
console.log('Updated Dota 2 game entry');

// Check failed items
const failedItems = [
  'Ghost Scepter',
  'Crella\'s Crozier',
  'Manta Style',
  'Ethereal Blade',
  'Philosopher\'s Stone',
  'Illusionist\'s Cape',
  'Greedy'
];

for (const name of failedItems) {
  const item = db.prepare('SELECT * FROM items WHERE game_id = 5 AND name = ?').get(name);
  if (item) {
    console.log(`${name}: dmg_min=${item.dmg_min}, dmg_max=${item.dmg_max}`);
  } else {
    console.log(`${name}: NOT FOUND`);
  }
}

// Fix the items with negative damage - set dmg_min=0, dmg_max=0 for utility items
const updateItem = db.prepare('UPDATE items SET dmg_min = 0, dmg_max = 0, updated_at = ? WHERE game_id = 5 AND name = ?');

for (const name of failedItems) {
  const item = db.prepare('SELECT * FROM items WHERE game_id = 5 AND name = ?').get(name);
  if (item && (item.dmg_min < 0 || item.dmg_max < 0 || item.dmg_min > item.dmg_max)) {
    updateItem.run(now, name);
    console.log(`Fixed: ${name}`);
  }
}

console.log('Done!');