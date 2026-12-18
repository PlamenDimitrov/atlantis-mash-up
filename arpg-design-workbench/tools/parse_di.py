"""Diablo Immortal items -> catalog rows (JSON list).

Inputs:
  1. fextralife.tsv  - tables read from diabloimmortal.wiki.fextralife.com in a browser
                       (the site refuses plain HTTP clients). One row per line:
                       page \t class \t cells... (weapons: name, slot, effect;
                       armor: name, slot, sockets, effect; rings/amulets: name, set, where;
                       Set_Items: set, pieces, bonuses).
  2. sggems.html     - samurai-gamers.com "All Legendary Gems" page (June 2022).
Output: JSON list of rows in the item-catalog.js schema.

Usage: python -I parse_di.py fextralife.tsv sggems.html out.json
"""
import html, json, re, sys

WIKI = 'https://diabloimmortal.wiki.fextralife.com/'
GEMS = 'https://samurai-gamers.com/diablo-immortal/all-legendary-gems-list/'

def clean(s):
    s = re.sub(r'<br\s*/?>', ' ', s); s = re.sub(r'<[^>]+>', '', s)
    s = html.unescape(s).replace('\u2019', "'").replace('\u2018', "'").replace('\u2014', '-').replace('\u2013', '-')
    return re.sub(r'\s+', ' ', s).strip()

def slot(s):
    s = s.strip()
    return {'Mainhand': 'Main Hand', 'Off Hand': 'Off-Hand'}.get(s, s)

def row(kind, name, cat, tier='', o='', req='', base='', src=''):
    return {'k': kind, 'n': name, 'b': base, 'c': cat, 't': tier, 'dmg': '', 'def': '', 'spd': '', 'req': req,
            'lvl': 1.0, 'o': o, 'src': src}

rows = []
sets = {}
for line in open(sys.argv[1], encoding='utf-8'):
    c = [x.strip() for x in line.rstrip('\n').split('\t')]
    if len(c) < 4: continue
    page, cls = c[0], c[1]
    src = WIKI + page
    if page.endswith('_Weapons'):
        name, sl, eff = c[2], slot(c[3]), c[4]
        rows.append(row('Legendary', name, 'Weapon ' + sl, req=cls + ' only', base=cls + ' ' + sl.lower(), o=eff, src=src))
    elif page.endswith('_Armor'):
        name, sl, sock, eff = c[2], slot(c[3]), c[4], c[5]
        rows.append(row('Legendary', name, 'Armor ' + sl, req=cls + ' only', base=cls + ' ' + sl.lower(),
                        o=eff + ('; Legendary gem sockets: ' + sock if sock else ''), src=src))
    elif page in ('Rings', 'Amulets'):
        name, setname, where = c[2], c[3], c[4]
        rows.append(row('Set', name, 'Set ' + page[:-1].lower(), req='Any class',
                        o='Set: ' + setname + '; Drops in: ' + where, src=src))
    elif page == 'Set_Items':
        sets[c[2]] = (c[3], c[4])

for setname, (pieces, bonus) in sets.items():
    rows.append(row('Set', setname, 'Set bonuses', req='Any class', o='Pieces: ' + pieces + '; ' + bonus, src=WIKI + 'Set_Items'))

# Legendary gems (samurai-gamers): Name | Stats | How to Get
h = open(sys.argv[2], encoding='utf-8', errors='replace').read()
t = h[h.find('<table>'):]; t = t[:t.find('</table>')]
gems = 0
for tr in re.findall(r'<tr>(.*?)</tr>', t, re.S):
    tds = re.findall(r'<td[^>]*>(.*?)</td>', tr, re.S)
    if len(tds) != 3: continue
    name = clean(tds[0])
    stats = [clean(x) for x in re.findall(r'<li[^>]*>(.*?)</li>', tds[1], re.S)] or [clean(tds[1])]
    how = [clean(x) for x in re.findall(r'<li[^>]*>(.*?)</li>', tds[2], re.S)] or [clean(tds[2])]
    res = next((re.search(r'Resonance by ([\[\]\d\-]+)', s).group(1) for s in stats if re.search(r'Resonance by ([\[\]\d\-]+)', s)), '')
    tier = {'15': '1-star', '30': '2-star'}.get(res, '5-star' if res.startswith('[') else '')
    rows.append(row('Legendary Gem', name, 'Legendary gems', tier=tier, req='Any class',
                    o='; '.join(stats) + ('; How to get: ' + ' | '.join(how) if how else ''), src=GEMS))
    gems += 1

json.dump(rows, open(sys.argv[3], 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
from collections import Counter
print(len(rows), 'rows; gems', gems, Counter((r['k'], r['c']) for r in rows))
