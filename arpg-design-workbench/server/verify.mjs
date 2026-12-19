import { DatabaseSync } from 'node:sqlite';

const db = new DatabaseSync('data/workbench.db');

// Check some key heroes
const keyHeroes = ['Anti-Mage', 'Axe', 'Crystal Maiden', 'Invoker', 'Pudge', 'Juggernaut', 'Phantom Assassin', 'Puck', 'Storm Spirit', 'Tinker'];
for (const name of keyHeroes) {
  const hero = db.prepare('SELECT * FROM heroes WHERE game_id = 5 AND name = ?').get(name);
  if (hero) {
    console.log(`${hero.name}: ${hero.primary_attribute} - ${hero.hero_class}`);
  } else {
    console.log(`${name}: NOT FOUND`);
  }
}

// Check some key items
const keyItems = ['Blink Dagger', 'Black King Bar', "Aghanim's Scepter", 'Divine Rapier', 'Heart of Tarrasque', 'Butterfly', 'Boots of Travel', 'Manta Style', 'Ethereal Blade', 'Ghost Scepter'];
for (const name of keyItems) {
  const item = db.prepare('SELECT name, dmg_min, dmg_max, options FROM items WHERE game_id = 5 AND name = ?').get(name);
  if (item) {
    console.log(`${item.name}: dmg ${item.dmg_min}-${item.dmg_max} | ${item.options.replace(/\n/g, ' | ')}`);
  } else {
    console.log(`${name}: NOT FOUND`);
  }
}