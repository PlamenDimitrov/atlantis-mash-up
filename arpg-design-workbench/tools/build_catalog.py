import json, re, sys
d2 = json.load(open(sys.argv[1], encoding='utf-8')); poe = json.load(open(sys.argv[2], encoding='utf-8'))
# Optional extra inputs: Diablo II uniques/sets/runewords (parse_d2_special.py) and D2R runewords (parse_d2r_runewords.py).
# An argument of the form di=<file> is the Diablo Immortal row list from parse_di.py (already in catalog form).
special = []; di = []
for extra in sys.argv[5:]:
    if extra.startswith('di='): di += json.load(open(extra[3:], encoding='utf-8'))
    else: special += json.load(open(extra, encoding='utf-8'))
def norm(s): return s.replace('\u2014', '-').replace('\u2013', '-').replace(' To ', ' to ').strip()
def num(s):
    m = re.search(r'\d+(\.\d+)?', s or ''); return float(m.group(0)) if m else None
def d2row(o):
    s = {k: norm(v) for k, v in o['stats'].items()}; used = set()
    def take(*keys):
        for k in keys:
            if k in s: used.add(k); return s[k]
        return ''
    dmg = []
    for k, lab in [('Min/Max 1h Damage', '1h'), ('Min/Max 1h Damage / (Barbarian Only)', '1h Barb'), ('Min/Max 2h Damage', '2h'), ('Two Hand Damage', '2h'), ('Two-Hand Damage', '2h'),
                   ('Throw Damage', 'throw'), ('Min/Max Dagger Damage', '1h'), ('Assassin Kick Damage', 'kick'), ('Paladin Smite Damage', 'smite')]:
        if k in s: used.add(k); dmg.append(lab + ' ' + re.sub(r'\s*\(.*?\)', '', s[k]).replace(' to ', '-'))
    dfn = take('Min/Max Defense')
    blk = take('% Block')
    spd = take('Speed by Class', 'Speed By Class', 'Speeds by Class', 'Speed for Amazon', 'Speed for Assassin', 'Speed for Necromancer', 'Speed for Paladin', 'Speed for Sorceress')
    lvl = take('Level Requirement', 'Level Required'); st = take('Min Strength'); dx = take('Min Dexterity')
    req = ', '.join(x for x in [('Level ' + lvl) if lvl else '', (st + ' Str') if st else '', (dx + ' Dex') if dx else ''] if x)
    other = '; '.join(k + ': ' + v for k, v in s.items() if k not in used)
    spd = re.sub(r'^\[(-?\d+)\]\s*/\s*', r'WSM \1; ', spd).replace(' / ', '; ')
    return {'k': 'Base', 'n': o['name'], 'b': '', 'c': re.sub(r'^(Normal|Exceptional|Elite)\s+', '', o['category']), 't': o['tier'], 'dmg': '; '.join(dmg),
            'def': dfn + ((' (block ' + blk + ')') if blk else ''), 'spd': spd, 'req': req, 'lvl': num(lvl) if lvl else 1.0, 'o': other,
            'src': o['source']}
def poerow(o):
    s = {k: norm(v) for k, v in o['stats'].items()}; used = set()
    def take(k):
        if k in s: used.add(k); return s[k]
        return ''
    dmg = take('Physical Damage'); dmg = ('phys ' + dmg) if dmg else ''
    crit = take('Critical Strike Chance'); aps = take('Attacks per Second'); rng = take('Weapon Range')
    defs = [lab + ' ' + take(k) for k, lab in [('Armour', 'AR'), ('Evasion Rating', 'EV'), ('Energy Shield', 'ES'), ('Ward', 'Ward'), ('Chance to Block', 'block')] if k in s]
    req = take('Requires'); lv = re.search(r'Level (\d+)', req)
    other = '; '.join((k + ': ' + v) if k != 'Properties' else v for k, v in s.items() if k not in used)
    spd = ', '.join(x for x in [(aps + ' APS') if aps else '', ('crit ' + crit) if crit else '', ('range ' + rng) if rng else ''] if x)
    return {'k': 'Base', 'n': o['name'], 'b': '', 'c': o['category'], 't': '', 'dmg': dmg, 'def': ', '.join(defs), 'spd': spd, 'req': req,
            'lvl': float(lv.group(1)) if lv else 1.0, 'o': other, 'src': o['source']}
def special_row(o):
    s = {k: norm(v) for k, v in o['stats'].items()}
    dmg = '; '.join(re.sub(r'\s*\([\d.\-]+ Avg\)', '', k.replace(' Damage', '').replace('One-Hand', '1h').replace('Two-Hand', '2h') + ' ' + v)
                    for k, v in s.items() if 'Damage' in k)
    lvl = s.get('Required Level', '')
    req = ', '.join(x for x in [('Level ' + lvl) if lvl else '', (s['Required Strength'] + ' Str') if s.get('Required Strength') else '',
                                (s['Required Dexterity'] + ' Dex') if s.get('Required Dexterity') else ''] if x)
    spd = ('WSM ' + s['Base Weapon Speed'].strip('[]')) if s.get('Base Weapon Speed') else ''
    extra = [k + ': ' + s[k] for k in ('Runes', 'Patch', 'Durability') if s.get(k)]
    mods = [norm(m) for m in o['mods']]
    if o['kind'] == 'Set' and o['category'] != 'Set bonus': extra.insert(0, 'Set: ' + o['set'])
    cat = o['category']
    if o['kind'] == 'Set': cat = 'Set bonuses' if cat == 'Set bonus' else 'Set items'
    tier = '' if cat in ('Rings', 'Amulets', 'Charms', 'Jewels') else o.get('tier', '')
    return {'k': o['kind'], 'n': o['name'].rstrip('*').strip(), 'b': o.get('base', ''), 'c': cat, 't': tier, 'dmg': dmg,
            'def': s.get('Defense', ''), 'spd': spd, 'req': req, 'lvl': num(lvl) if lvl else 1.0, 'o': '; '.join(extra + mods), 'src': o['source']}

cat = {
  'diablo-ii-resurrected': {
    'source': 'Blizzard classic Diablo II: Lord of Destruction item pages (archived mirror of classic.battle.net, at classic.hiveworkshop.com)',
    'note': 'Base weapons and armor (normal, exceptional, elite), unique items, set items with full-set bonuses, and runewords. Base, unique, set and classic runeword values are from the Lord of Destruction era pages (patch 1.11); Resurrected patch 2.4 changed some set bonuses, which are not reflected here. The 15 runewords added in Resurrected patches 2.4 and 2.6 come from Blizzard\'s patch notes (news.blizzard.com).',
    'items': [d2row(o) for o in d2] + [special_row(o) for o in special] },
  'path-of-exile': {
    'source': 'poedb.tw base item pages (Path of Exile 1)',
    'note': 'Every base item poedb lists per class, including some special or legacy bases. Damage is base physical damage before modifiers.',
    'items': [poerow(o) for o in poe] }
}
if di:
    cat['diablo-immortal'] = {
      'source': 'Diablo Immortal wiki at fextralife (legendary weapons and armor per class, set rings, amulets and set bonuses) and samurai-gamers.com (legendary gems)',
      'note': 'Launch-era data (pages last edited May-June 2022): the six launch classes only, no Blood Knight or later classes, items or gems. Legendary items in Diablo Immortal roll their base stats with item level, so the pages give only the fixed legendary effect, not damage or armor numbers; level is unknown (shown as 1). Some wiki effects still read X or ??? where the wiki had no number. Gem tier is read from the resonance value (15 = 1-star, 30 = 2-star, a range = 5-star).',
      'items': di }
js = '// Item catalog scraped ' + sys.argv[4] + ' from the sources named in each entry. Generated file: rebuild, do not hand-edit.\n' + \
     'var ARPGWB_CATALOG = ' + json.dumps(cat, ensure_ascii=False, separators=(',', ':')) + ';\n' + \
     "if (typeof module !== 'undefined' && module.exports) module.exports = ARPGWB_CATALOG;\n"
open(sys.argv[3], 'w', encoding='utf-8', newline='\n').write(js)
print(len(js), {k: len(v['items']) for k, v in cat.items()})
print(cat['diablo-ii-resurrected']['items'][5]); print([i for i in cat['diablo-ii-resurrected']['items'] if i['c']=='Armor'][0]); print(cat['path-of-exile']['items'][300])
