# Parses Diablo II unique, set and runeword pages (classic.battle.net archive) into raw item rows.
import re, sys, json, os, html
root = sys.argv[1]; BASE = 'https://classic.hiveworkshop.com/diablo2exp/items/'
def clean(x):
    x = re.sub(r'<!-+[\s\S]*?-+>', ' ', x); x = re.sub(r'<!-+[\s\S]*$', '', x)
    x = re.sub(r'<[^>]+>', ' ', x); x = html.unescape(x).replace('\xa0', ' ')
    return re.sub(r'\s+', ' ', x).strip()
def lines(x):
    return [l for l in (clean(p) for p in re.split(r'<br\s*/?>', x, flags=re.I)) if l]
def main(t):
    i = t.find('MAIN CONTENT'); j = t.find('END MAIN CONTENT')
    return t[i:j if j > i else len(t)]
def split_stats(ls):
    stats, mods = {}, []
    for l in ls:
        l = l.replace('(varies)', '').strip(); l = re.sub(r'\s+', ' ', l)
        m = re.match(r'^(One-Hand Damage|Two-Hand Damage|Throw Damage|Damage|Smite Damage|Kick Damage|Assassin Kick Damage|Defense|Required Level|Required Strength|Required Dexterity|Durability|Base Weapon Speed|Chance to Block|Block)\s*:\s*(.*)$', l, re.I)
        if m and m.group(1) not in stats: stats[m.group(1)] = m.group(2).strip()
        elif m: mods.append(l)
        elif l: mods.append(l)
    return stats, mods
out = []
# Uniques
for tier in ['normal', 'exceptional', 'elite']:
    d = os.path.join(root, 'uniques', tier)
    for fn in sorted(os.listdir(d)):
        t = main(open(os.path.join(d, fn), encoding='latin-1').read())
        tm = re.search(r'<b>([^<]*Unique[^<]*)</b>', t, re.I); title = clean(tm.group(1)) if tm else fn
        cat = re.sub(r'^(Normal|Exceptional|Elite)\s+', '', title).replace('Unique ', '').strip()
        for row in re.split(r'<tr', t, flags=re.I)[1:]:
            tds = re.split(r'<td', row, flags=re.I)[1:]
            if len(tds) < 2: continue
            nm = re.search(r'<b>([\s\S]*?)</b>', tds[0], re.I)
            if not nm: continue
            name = clean(nm.group(1)); cs = [clean(c) for c in re.findall(r'<center>([\s\S]*?)</center>', tds[0], re.I)]
            base = next((c for c in cs if c and c != name), '')
            body = re.sub(r'^[^>]*>', '', tds[1])
            stats, mods = split_stats(lines(body))
            if not name or (not stats and not mods): continue
            out.append({'kind': 'Unique', 'name': name, 'base': base, 'category': cat, 'tier': tier.capitalize(), 'stats': stats, 'mods': mods,
                        'source': BASE + 'uniques/' + tier + '/' + fn})
# Sets
for fn in sorted(os.listdir(os.path.join(root, 'sets'))):
    if not fn.startswith('sets'): continue
    t = open(os.path.join(root, 'sets', fn), encoding='latin-1').read(); t = t[:t.find('END MAIN CONTENT')]
    parts = re.split(r'(<img[^>]*headers/(?:items-)?sets-[^"]*"[^>]*alt="[^"]*"[^>]*>)', t)
    for k in range(1, len(parts), 2):
        setname = clean(re.search(r'alt="([^"]*)"', parts[k]).group(1)); body = parts[k + 1]
        bonus = re.search(r'<td rowspan[^>]*>([\s\S]*?)</td>', body, re.I)
        if bonus:
            bl = lines(bonus.group(1))
            out.append({'kind': 'Set', 'name': setname + ' (full set)', 'base': '', 'category': 'Set bonus', 'tier': '', 'stats': {}, 'mods': bl,
                        'source': BASE + 'sets/' + fn, 'set': setname})
        for row in re.split(r'<tr', body, flags=re.I)[1:]:
            tds = re.split(r'<td', row, flags=re.I)[1:]
            if len(tds) < 2: continue
            nm = re.search(r'<b>([\s\S]*?)</b>\s*<br>\s*([^<]*)', tds[0], re.I)
            if not nm: continue
            stats, mods = split_stats(lines(re.sub(r'^[^>]*>', '', tds[1])))
            out.append({'kind': 'Set', 'name': clean(nm.group(1)), 'base': clean(nm.group(2)), 'category': 'Set: ' + setname, 'tier': '', 'stats': stats,
                        'mods': mods, 'source': BASE + 'sets/' + fn, 'set': setname})
# Runewords
for fn, patch in [('runewords-original.shtml', 'original'), ('runewords-110.shtml', '1.10'), ('runewords-111.shtml', '1.11')]:
    t = main(open(os.path.join(root, fn), encoding='latin-1').read())
    for row in re.split(r'<tr', t, flags=re.I)[1:]:
        tds = re.split(r'<td', row, flags=re.I)[1:]
        if len(tds) < 4: continue
        cells = [re.sub(r'^[^>]*>', '', c) for c in tds]
        name = clean(cells[0]); allowed = clean(cells[1]); order = clean(cells[2])
        if not name or '+' not in order and len(order.split()) > 1: continue
        ls = lines(cells[3])
        out.append({'kind': 'Runeword', 'name': name, 'base': allowed, 'category': 'Runeword', 'tier': '', 'stats': {'Runes': order, 'Patch': patch},
                    'mods': [l.replace('(varies)', '').strip() for l in ls], 'source': BASE + fn})
json.dump(out, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
from collections import Counter
print(len(out), Counter(o['kind'] for o in out))
for k in ['Unique', 'Set', 'Runeword']:
    for o in [x for x in out if x['kind'] == k][:2]: print(json.dumps(o, ensure_ascii=False)[:700])
print(Counter(o['category'] for o in out if o['kind'] == 'Unique'))
