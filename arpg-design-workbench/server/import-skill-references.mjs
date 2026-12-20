// Import the checked-in GW2 and Grim Dawn research snapshots.
// Usage: node server/import-skill-references.mjs
import { readFileSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { openDb } from './db.mjs';

const here = path.dirname(fileURLToPath(import.meta.url));
const read = file => JSON.parse(readFileSync(path.join(here, 'import', file), 'utf8'));
const db = openDb(process.env.WORKBENCH_DB || path.join(here, 'data', 'workbench.db'));
const gw = read('gw2-skill-reference.json');
const gd = read('grim-dawn-skill-reference.json');
const delivery = {
  14388: 'Leap and landing impact', 14502: 'Instant strike', 14412: 'Timed stance',
  14402: 'Instant heal', 14403: 'Instant shout', 21815: 'Timed stance',
  5857: 'Persistent deployment', 5825: 'Movement trail / persistent patches',
  5968: 'Instant self effect', 6161: 'Ground deployment / triggered impact',
  5838: 'Persistent deployment', 5868: 'Delayed drop / persistent deployments',
  5734: 'Persistent zone', 5569: 'Instant heal after cast', 5638: 'Area impact',
  5507: 'Channeled pulses', 5639: 'Timed self effect', 5641: 'Timed shield / triggered burst',
  9128: 'Persistent zone', 9187: 'Persistent zone', 9083: 'Channeled pulses',
  9246: 'Teleport and area heal', 9154: 'Channeled self effect', 9245: 'Instant area impact after cast'
};
// Geometry uses rank-one values where the source table scales by rank.
const geometry = {
  Forcewave: ['','10 m length','','line'], Blitz: ['','','3','180° arc at target'],
  'War Cry': ['','5 m','','circle at caster'], Overguard: ['','','','self'],
  Grenado: ['','4.5 m','','circle at ground impact'], Flashbang: ['','5.0 m','','circle at ground impact'],
  'Blackwater Cocktail': ['','2.5 m','','circle at ground impact'],
  'Canister Bomb': ['','3.2 m','','circle at impact plus secondary bursts'],
  "Panetti's Replicating Missile": ['','0.5 m','','circle at projectile impact'],
  "Callidor's Tempest": ['','4.2 m','','circle at caster'],
  "Olexra's Flash Freeze": ['','5 m','','circle at caster'], Nullification: ['','2.5 m','','circle at ground impact'],
  "Dreeg's Evil Eye": ['','0.5 m','','circle at projectile impact'],
  'Bloody Pox': ['','4 m spread','','spread from affected enemies'],
  'Curse of Frailty': ['','3.0 m','','circle at ground selection'],
  'Blood of Dreeg': ['','20 m','','circle at caster']
};
const gdDelivery = {
  Forcewave:'Traveling wave', Blitz:'Dash and impact', 'War Cry':'Instant area application',
  Overguard:'Timed self buff', Grenado:'Projectile and impact', Flashbang:'Projectile and impact',
  'Blackwater Cocktail':'Projectile and persistent zone', 'Canister Bomb':'Projectile and secondary impacts',
  "Panetti's Replicating Missile":'Projectile and fragments', "Callidor's Tempest":'Instant area impact',
  "Olexra's Flash Freeze":'Instant area application', Nullification:'Area application',
  "Dreeg's Evil Eye":'Projectile and damage over time', 'Bloody Pox':'Persistent debuff with spread',
  'Curse of Frailty':'Instant area application', 'Blood of Dreeg':'Immediate heal and timed buff'
};
// Recharge and effect duration are independent of rank unless the rank table says otherwise.
const gdTiming = {
  Forcewave: ['2.8 s',''], Blitz: ['3.5 s',''], 'War Cry': ['7.5 s','5 s damage reduction'],
  Overguard: ['24 s','10 s'], Grenado: ['2.5 s',''], Flashbang: ['1 s','3–5 s confusion / 6 s defense reduction'],
  'Blackwater Cocktail': ['', 'See rank table'], 'Canister Bomb': ['4.5 s','2 s burn'],
  "Panetti's Replicating Missile": ['', ''], "Callidor's Tempest": ['', ''],
  "Olexra's Flash Freeze": ['6 s','See rank table'], Nullification: ['See rank table','1 s area / 12–16 s debuff'],
  "Dreeg's Evil Eye": ['No cooldown','3 s poison'], 'Bloody Pox': ['', '5 s'],
  'Curse of Frailty': ['', 'See rank table'], 'Blood of Dreeg': ['12 s','60 s buff']
};
const line = (label, value) => label + ': ' + (value ?? '');
function factText(f) {
  const details = Object.entries(f).filter(([k]) => !['text','type','icon','description'].includes(k))
    .map(([k,v]) => k + '=' + (typeof v === 'object' ? JSON.stringify(v) : v)).join(', ');
  return f.text + (details ? ' (' + details + ')' : '');
}
function gwDescription(s) {
  const range = s.facts.filter(f => f.type === 'Range').map(f => f.value + ' game units').join(', ');
  const radius = s.facts.filter(f => /radius/i.test(f.text)).map(f => f.text + ' ' + f.distance + ' game units').join(', ');
  const limits = s.facts.filter(f => /number of (allied )?targets/i.test(f.text)).map(f => f.value).join(', ');
  const cooldown = s.facts.filter(f => f.type === 'Recharge').map(f => f.value + ' s').join(', ');
  const durations = s.facts.filter(f => f.type === 'Time' && /duration/i.test(f.text)).map(f => f.duration + ' s').join(', ');
  return [s.summary, line('Class',s.cls), line('Game version',''), line('Target / center / shape / affected',s.target),
    line('Cast range',range), line('Effect radius',radius), line('Target limit',limits),
    line('Delivery',delivery[s.id]), line('Cast time',s.activation ? s.activation + ' s' : ''),
    line('Travel time',''), line('Cooldown',cooldown), line('Effect duration',durations),
    'API base facts: ' + s.facts.map(factText).join(' | '),
    'Trait-dependent facts: ' + s.traitedFacts.map(factText).join(' | '),
    'Ranks: no base-skill rank progression recorded.',
    line('Wiki timing reference',s.wiki)].join('\n');
}
function gdDescription(s) {
  const [range,radius,limit,shape] = geometry[s.name] || ['','','',''];
  const [cooldown,duration] = gdTiming[s.name] || ['',''];
  const modifierLinks = s.modifiers.split(/[,;]/).map(x => x.trim().replace(/ transmuter$/, ''))
    .filter(Boolean).map(name => name + ' https://wikiwiki.jp/gdcrate/Masteries/' +
      s.cls + '/' + encodeURIComponent(name)).join(' | ');
  return [s.summary, line('Mastery',s.cls), line('Game version',''),
    line('Target / center / affected',s.target), line('Area shape',shape),
    line('Cast range',s.name === 'Blitz' ? 'Unlimited; requires a target' : ''),
    line(s.name === 'Forcewave' ? 'Effect length' : 'Effect radius (rank 1)',radius), line('Target limit',limit),
    line('Delivery',gdDelivery[s.name]), line('Cast time',''), line('Travel time',''),
    line('Cooldown',cooldown), line('Effect duration',duration),
    line('Timing / other base details',s.timing),
    'Base ranks (normal maximum ' + s.max + ')',
    ...Object.entries(s.samples).map(([rank,values]) => 'Rank ' + rank + ' | ' +
      values.map((v,i) => s.columns[i] + ' ' + v).join(' | ')),
    line('Linked modifiers / transmuters (separate from base ranks)',s.modifiers),
    line('Modifier references',modifierLinks),
    'Mastery guide: https://www.grimdawn.com/guide/character/masteries/'].join('\n');
}
const noteBlock = [
  '[Skill reference imports — Atlantis design notes]',
  '- Guild Wars 2 / Sanctuary: Place a 2-tile-radius shelter on a chosen tile. Pulse healing to allies and obstruct hostile projectiles while it persists.',
  '- Guild Wars 2 / Stomp: Move to the selected tile, then launch enemies within 1 tile of the landing point. Grant brief stability on landing.',
  '- Grim Dawn / Blackwater Cocktail: Lock the ground tile at cast time. On impact, leave a 2-tile-radius zone that pulses damage and weakens enemies.',
  '- Grim Dawn / Bloody Pox: Mark one enemy. Each pulse can spread the mark to enemies within 2 tiles of an affected enemy.',
  '- Grim Dawn / Curse of Frailty: Apply a slow and resistance reduction to enemies within 2 tiles of the selected tile. Let rank investment extend duration and area independently.',
  '[/Skill reference imports]'
].join('\n');

db.exec('BEGIN IMMEDIATE');
try {
  for (const [id,name,entries,describe] of [
    [11,'Guild Wars 2',gw,gwDescription], [12,'Grim Dawn',gd,gdDescription]
  ]) {
    const game = db.prepare('SELECT * FROM games WHERE id=?').get(id);
    if (!game || game.name !== name) throw new Error('Unexpected game identity for ' + id);
    const now = new Date().toISOString();
    for (const s of entries) {
      let hero = db.prepare('SELECT id FROM heroes WHERE game_id=? AND name=?').get(id,s.cls);
      if (!hero) {
        const r = db.prepare('INSERT INTO heroes (game_id,name,hero_class,primary_attribute,updated_at) VALUES (?,?,?,?,?)')
          .run(id,s.cls,s.cls,'UNI',now);
        hero = { id: Number(r.lastInsertRowid) };
      }
      const source = s.source || s.url;
      const icon = s.icon || '';
      const description = describe(s);
      const existing = db.prepare('SELECT id,source_url FROM skills WHERE game_id=? AND hero_id=? AND name=?')
        .all(id,hero.id,s.name);
      if (existing.length > 1 || (existing.length && existing[0].source_url !== source))
        throw new Error('Conflicting existing skill: ' + name + ' / ' + s.name);
      if (existing.length) {
        db.prepare('UPDATE skills SET description=?,icon_url=?,updated_at=? WHERE id=?')
          .run(description,icon,now,existing[0].id);
      } else {
        db.prepare('INSERT INTO skills (game_id,hero_id,name,description,icon_url,source_url,updated_at) VALUES (?,?,?,?,?,?,?)')
          .run(id,hero.id,s.name,description,icon,source,now);
      }
    }
    if (game.status === 'not researched')
      db.prepare('UPDATE games SET status=?,updated_at=? WHERE id=?').run('researched',now,id);
  }
  const game = db.prepare('SELECT notes FROM games WHERE id=10').get();
  if (!game || !game.notes.includes('Skill reference research')) throw new Error('Research note missing');
  const marker = /\[Skill reference imports — Atlantis design notes\][\s\S]*?\[\/Skill reference imports\]/;
  const notes = marker.test(game.notes) ? game.notes.replace(marker,noteBlock) : game.notes.trimEnd() + '\n\n' + noteBlock;
  if (notes !== game.notes)
    db.prepare('UPDATE games SET notes=?,updated_at=? WHERE id=10').run(notes,new Date().toISOString());
  db.exec('COMMIT');
  console.log('Imported ' + gw.length + ' Guild Wars 2 and ' + gd.length + ' Grim Dawn skills.');
} catch (error) {
  db.exec('ROLLBACK');
  throw error;
} finally {
  db.close();
}
