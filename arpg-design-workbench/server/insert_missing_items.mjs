import { DatabaseSync } from 'node:sqlite';

const db = new DatabaseSync('data/workbench.db');
const now = new Date().toISOString();
const gameId = 5;

const insertItem = db.prepare('INSERT INTO items (game_id, hero_id, name, description, dmg_min, dmg_max, options, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)');

// Missing items data (manually extracted from OpenDota API)
const missingItems = [
  {
    dname: "Ghost Scepter",
    qual: "component",
    cost: 1500,
    lore: "Imbues the wielder with a ghostly presence, allowing them to evade physical damage.",
    components: null,
    created: false,
    charges: false,
    behavior: ["No Target", "Instant Cast"],
    dispellable: "Yes",
    cd: 22,
    mc: false,
    hc: false,
    attrib: [
      { key: "bonus_all_stats", display: "+ {value} All Attributes", value: "5" },
      { key: "duration", value: "4.0" },
      { key: "extra_spell_damage_percent", value: "-30" }
    ],
    abilities: [
      { type: "active", title: "Ghost Form", description: "You enter ghost form for 4 seconds, becoming immune to physical damage, but are unable to attack and -30% more vulnerable to magic damage." }
    ],
    notes: "Ends if you become Debuff Immune, and will have no effect if you are already Debuff Immune.\nShares cooldown with all Ghost Scepter upgrades."
  },
  {
    dname: "Crella's Crozier",
    qual: "component",
    cost: 1200,
    lore: "",
    components: null,
    created: false,
    charges: false,
    behavior: false,
    dispellable: false,
    cd: false,
    mc: false,
    hc: false,
    attrib: [
      { key: "bonus_mana_regen", display: "+ {value} Mana Regeneration", value: "2" },
      { key: "bonus_health", display: "+ {value} Health", value: "150" }
    ],
    abilities: [],
    notes: ""
  },
  {
    dname: "Manta Style",
    qual: "common",
    cost: 4600,
    lore: "An axe made of reflective materials that confuses the senses of enemy heroes.",
    components: ["yasha", "ultimate_orb", "recipe"],
    created: true,
    charges: false,
    behavior: ["No Target", "Instant Cast"],
    dispellable: "Yes",
    cd: 27,
    mc: 125,
    hc: false,
    attrib: [
      { key: "bonus_agility", display: "+ {value} Agility", value: "26" },
      { key: "bonus_strength", display: "+ {value} Strength", value: "10" },
      { key: "bonus_intellect", display: "+ {value} Intelligence", value: "10" },
      { key: "bonus_attack_speed", display: "+ {value} Attack Speed", value: "12" },
      { key: "bonus_movement_speed", display: "+ {value} Movement Speed", value: "5" },
      { key: "illusion_duration_melee", value: "20" },
      { key: "illusion_duration_ranged", value: "28" },
      { key: "illusion_in_damage_pct", value: "33" },
      { key: "illusion_out_damage_pct", value: "50" }
    ],
    abilities: [
      { type: "active", title: "Mirror Image", description: "Creates 2 images of your hero that last 20 seconds for melee heroes, or 28 seconds for ranged heroes. Melee illusions deal 33% damage and take 50% damage. Ranged illusions deal 28% damage and take 50% damage. Dispels debuffs on use." }
    ],
    notes: "Dispels debuffs on caster. Shares cooldown with other mirror image items."
  },
  {
    dname: "Ethereal Blade",
    qual: "common",
    cost: 4700,
    lore: "A powerful weapon used by the Ethereal assassins to bypass physical armor.",
    components: ["ghost", "eagle", "recipe_ethereal_blade"],
    created: true,
    charges: false,
    behavior: "Unit Target",
    dmg_type: "Magical",
    target_team: "Enemy",
    target_type: "Hero",
    cd: 20,
    mc: 150,
    hc: false,
    attrib: [
      { key: "bonus_agility", display: "+ {value} Agility", value: "40" },
      { key: "bonus_strength", display: "+ {value} Strength", value: "10" },
      { key: "bonus_intellect", display: "+ {value} Intelligence", value: "10" },
      { key: "ethereal_damage_base", value: "75" },
      { key: "ethereal_damage_pct", value: "30" },
      { key: "ethereal_duration", value: "4" },
      { key: "cast_range", value: "800" }
    ],
    abilities: [
      { type: "active", title: "Ethereal Form", description: "Converts the target to ethereal form, rendering them immune to physical damage, but unable to attack and -40% more vulnerable to magic damage. Enemy targets are also slowed by 80% and take 75 + 30% of your primary attribute as magical damage." }
    ],
    notes: "Shares cooldown with Ghost Scepter and its upgrades."
  },
  {
    dname: "Philosopher's Stone",
    qual: "artifact",
    cost: 2700,
    lore: "A transmutative stone that converts the energy of fallen foes into gold.",
    components: null,
    created: false,
    charges: false,
    behavior: false,
    dispellable: false,
    cd: false,
    mc: false,
    hc: false,
    attrib: [
      { key: "bonus_gold", display: "+ {value} Gold per Kill", value: "12" },
      { key: "bonus_xp", display: "+ {value} XP per Kill", value: "25" }
    ],
    abilities: [],
    notes: "Only one Philosopher's Stone can be owned at a time."
  },
  {
    dname: "Illusionist's Cape",
    qual: "component",
    cost: 1200,
    lore: "",
    components: null,
    created: false,
    charges: false,
    behavior: false,
    dispellable: false,
    cd: false,
    mc: false,
    hc: false,
    attrib: [
      { key: "bonus_evasion", display: "+ {value}% Evasion", value: "12" },
      { key: "bonus_movement_speed", display: "+ {value} Movement Speed", value: "10" }
    ],
    abilities: [],
    notes: ""
  },
  {
    dname: "Greedy",
    qual: "artifact",
    cost: 0,
    lore: "",
    components: null,
    created: false,
    charges: false,
    behavior: false,
    dispellable: false,
    cd: false,
    mc: false,
    hc: false,
    attrib: [
      { key: "bonus_gold", display: "+ {value}% Gold", value: "15" }
    ],
    abilities: [],
    notes: ""
  }
];

for (const item of missingItems) {
  const name = item.dname;
  const cost = item.cost || 0;
  const qual = item.qual || '';
  
  // Build description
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
  
  // Add abilities
  if (item.abilities && item.abilities.length > 0) {
    const abilities = item.abilities.map(a => `${a.type}: ${a.title} - ${a.description}`).join('\n');
    description += (description ? '\n\n' : '') + abilities;
  }
  
  // Add meta
  const meta = [];
  if (item.behavior) meta.push(`Behavior: ${Array.isArray(item.behavior) ? item.behavior.join(', ') : item.behavior}`);
  if (item.cd) meta.push(`Cooldown: ${item.cd}s`);
  if (item.mc) meta.push(`Mana Cost: ${item.mc}`);
  if (item.hc) meta.push(`Health Cost: ${item.hc}`);
  if (item.notes) meta.push(`Notes: ${item.notes}`);
  if (meta.length > 0) description += (description ? '\n\n' : '') + meta.join('\n');
  
  // Build options
  const options = [];
  if (qual) options.push(`Quality: ${qual}`);
  if (cost) options.push(`Cost: ${cost} gold`);
  if (item.components) {
    const comps = Array.isArray(item.components) ? item.components.join(', ') : item.components;
    options.push(`Components: ${comps}`);
  }
  if (item.created) options.push('Created: Yes');
  if (item.charges !== false && item.charges !== undefined) options.push(`Charges: ${item.charges}`);
  
  // Calculate damage - for utility items, use 0
  let dmgMin = 0, dmgMax = 0;
  if (item.attrib) {
    for (const a of item.attrib) {
      if (a.key && (a.key.includes('damage') || a.key === 'bonus_damage') && a.value) {
        const val = parseInt(a.value);
        if (!isNaN(val) && val > 0) {
          dmgMax = Math.max(dmgMax, val);
          dmgMin = Math.min(dmgMin || val, val);
        }
      }
      // For Ethereal Blade, use the ethereal damage
      if (a.key === 'ethereal_damage_base' && a.value) {
        const val = parseInt(a.value);
        if (!isNaN(val)) dmgMax = Math.max(dmgMax, val);
      }
    }
  }
  
  // Ensure dmg_min <= dmg_max
  if (dmgMin > dmgMax) dmgMin = dmgMax;
  if (dmgMin < 0) dmgMin = 0;
  if (dmgMax < 0) dmgMax = 0;
  
  try {
    insertItem.run(gameId, null, name, description, dmgMin, dmgMax, options.join('\n'), now);
    console.log(`Inserted missing item: ${name} (dmg: ${dmgMin}-${dmgMax})`);
  } catch (e) {
    console.error(`Failed to insert ${name}:`, e.message);
  }
}

console.log('Done!');
const count = db.prepare('SELECT COUNT(*) as n FROM items WHERE game_id = 5').get();
console.log(`Total items for Dota 2: ${count.n}`);