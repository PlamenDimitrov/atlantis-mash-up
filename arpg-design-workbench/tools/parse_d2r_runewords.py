# Parses the new-runeword tables from Blizzard's Diablo II: Resurrected patch notes (2.4 and 2.6). Struck-out (<s>) PTR values are dropped.
import re, sys, json, html
def clean(x):
    x = re.sub(r'<[^>]+>', ' ', x); x = html.unescape(x).replace('\xa0', ' ')
    return re.sub(r'\s+', ' ', x).strip()
out = []
for path, url, patch in [(sys.argv[1], 'https://news.blizzard.com/en-gb/article/23788293/diablo-ii-resurrected-patch-2-4-ladder-now-live', '2.4 (D2R)'),
                         (sys.argv[2], 'https://news.blizzard.com/en-us/article/23899624/diablo-ii-resurrected-ladder-season-three-has-concluded', '2.6 (D2R)')]:
    t = open(path, encoding='utf-8', errors='replace').read()
    t = re.sub(r'<s>[\s\S]*?</s>', '', t, flags=re.I)
    for tb in re.findall(r'<table[\s\S]*?</table>', t, re.I):
        rows = re.findall(r'<tr[\s\S]*?</tr>', tb, re.I)
        if not rows: continue
        head = [clean(c) for c in re.findall(r'<t[dh][^>]*>([\s\S]*?)</t[dh]>', rows[0], re.I)]
        if not head or not head[0].startswith('New Rune Word'): continue
        col = {h.split()[0].lower(): i for i, h in enumerate(head)}
        for r in rows[1:]:
            cells = re.findall(r'<td[^>]*>([\s\S]*?)</td>', r, re.I)
            if len(cells) != len(head): continue
            name = clean(cells[0])
            statcell = cells[-1]
            items = [clean(li) for li in re.findall(r'<li[^>]*>([\s\S]*?)(?=<li|</ul|</li)', statcell, re.I)]
            items = [i for i in items if i] or [l for l in (clean(p) for p in re.split(r'<br\s*/?>|</p>', statcell, flags=re.I)) if l]
            runes = re.sub(r'\blo\b', 'Io', clean(cells[col['rune']]))
            stats = {'Runes': runes, 'Patch': patch}
            if 'character' in col: stats['Required Level'] = clean(cells[col['character']])
            out.append({'kind': 'Runeword', 'name': name, 'base': clean(cells[col['allowed']]), 'category': 'Runeword', 'tier': '',
                        'stats': stats, 'mods': items, 'source': url})
json.dump(out, open(sys.argv[3], 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print(len(out), [o['name'] for o in out])
for o in out:
    if o['name'] in ('Hustle', 'Mist', 'Cure'): print(json.dumps(o, ensure_ascii=False))
