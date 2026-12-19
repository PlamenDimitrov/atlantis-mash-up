import { DatabaseSync } from 'node:sqlite';
// fetch is global in Node 22+

const dbFile = 'data/workbench.db';
const db = new DatabaseSync(dbFile);
db.exec('PRAGMA foreign_keys = ON;');

const now = new Date().toISOString();
const gameId = 5; // Dota 2

// Map Dota 2 primary_attr to workbench attributes
function mapAttribute(attr) {
  switch (attr) {
    case 'str': return 'STR';
    case 'agi': return 'AGI';
    case 'int': return 'INT';
    case 'all': return 'INT'; // Universal heroes -> INT as default
    default: return 'STR';
  }
}

// Fetch heroes from OpenDota
async function fetchHeroes() {
  const res = await fetch('https://api.opendota.com/api/heroes');
  return res.json();
}

// Fetch items from OpenDota constants
async function fetchItems() {
  const res = await fetch('https://api.opendota.com/api/constants/items');
  return res.json();
}

// Insert heroes
async function insertHeroes(heroes) {
  const insertHero = db.prepare('INSERT INTO heroes (game_id, name, hero_class, description, primary_attribute, updated_at) VALUES (?, ?, ?, ?, ?, ?)');
  
  for (const hero of heroes) {
    const primaryAttr = mapAttribute(hero.primary_attr);
    const heroClass = hero.roles.join(', ');
    const description = `${hero.localized_name} is a ${hero.attack_type} ${primaryAttr} hero. Roles: ${heroClass}.`;
    
    try {
      insertHero.run(gameId, hero.localized_name, heroClass, description, primaryAttr, now);
      console.log(`Inserted hero: ${hero.localized_name} (${primaryAttr})`);
    } catch (e) {
      console.error(`Failed to insert ${hero.localized_name}:`, e.message);
    }
  }
}

// Insert items
async function insertItems(itemsObj) {
  const insertItem = db.prepare('INSERT INTO items (game_id, hero_id, name, description, dmg_min, dmg_max, options, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)');
  
  // Convert items object to array and filter out recipes
  const items = Object.values(itemsObj).filter(item => 
    item.dname && 
    !item.dname.toLowerCase().includes('recipe') &&
    item.id
  );
  
  for (const item of items) {
    const name = item.dname;
    const cost = item.cost || 0;
    const qual = item.qual || '';
    
    // Build description from abilities, attrib, and lore
    let description = item.lore || '';
    
    // Add attributes
    if (item.attrib && item.attrib.length > 0) {
      const attrs = item.attrib.map(a => {
        if (a.display) return a.display.replace('{value}', a.value);
        if (a.key && a.value) return `${a.key}: ${a.value}`;
        return '';
      }).filter(Boolean).join('; ');
      if (attrs) description += (description ? '\n\n' : '') + attrs;
    }
    
    // Add active/passive abilities
    if (item.abilities && item.abilities.length > 0) {
      const abilities = item.abilities.map(a => `${a.type}: ${a.title} - ${a.description}`).join('\n');
      description += (description ? '\n\n' : '') + abilities;
    }
    
    // Add behavior, cooldown, mana cost
    const meta = [];
    if (item.behavior) meta.push(`Behavior: ${Array.isArray(item.behavior) ? item.behavior.join(', ') : item.behavior}`);
    if (item.cd) meta.push(`Cooldown: ${item.cd}s`);
    if (item.mc) meta.push(`Mana Cost: ${item.mc}`);
    if (item.hc) meta.push(`Health Cost: ${item.hc}`);
    if (item.notes) meta.push(`Notes: ${item.notes}`);
    if (meta.length > 0) description += (description ? '\n\n' : '') + meta.join('\n');
    
    // Build options string (one per line)
    const options = [];
    if (qual) options.push(`Quality: ${qual}`);
    if (cost) options.push(`Cost: ${cost} gold`);
    if (item.components) {
      const comps = Array.isArray(item.components) ? item.components.join(', ') : item.components;
      options.push(`Components: ${comps}`);
    }
    if (item.created) options.push('Created: Yes');
    if (item.charges !== false && item.charges !== undefined) options.push(`Charges: ${item.charges}`);
    
    // Estimate damage from attributes
    let dmgMin = 0, dmgMax = 0;
    if (item.attrib) {
      for (const a of item.attrib) {
        if (a.key && a.key.includes('damage') && a.value) {
          const val = parseInt(a.value);
          if (!isNaN(val)) {
            dmgMax = Math.max(dmgMax, val);
            dmgMin = Math.min(dmgMin || val, val);
          }
        }
        if (a.key === 'bonus_damage' && a.value) {
          const val = parseInt(a.value);
          if (!isNaN(val)) {
            dmgMax = Math.max(dmgMax, val);
            dmgMin = Math.min(dmgMin || val, val);
          }
        }
      }
    }
    
    try {
      insertItem.run(gameId, null, name, description, dmgMin, dmgMax, options.join('\n'), now);
      console.log(`Inserted item: ${name}`);
    } catch (e) {
      console.error(`Failed to insert ${name}:`, e.message);
    }
  }
}

async function main() {
  console.log('Fetching Dota 2 heroes...');
  const heroes = await fetchHeroes();
  console.log(`Got ${heroes.length} heroes`);
  
  console.log('Fetching Dota 2 items...');
  const items = await fetchItems();
  console.log(`Got ${Object.keys(items).length} items`);
  
  console.log('Inserting heroes...');
  await insertHeroes(heroes);
  
  console.log('Inserting items...');
  await insertItems(items);
  
  console.log('Done!');
  
  // Verify
  const heroCount = db.prepare('SELECT COUNT(*) as n FROM heroes WHERE game_id = ?').get(gameId);
  const itemCount = db.prepare('SELECT COUNT(*) as n FROM items WHERE game_id = ?').get(gameId);
  console.log(`Total heroes: ${heroCount.n}`);
  console.log(`Total items: ${itemCount.n}`);
}

main().catch(console.error);