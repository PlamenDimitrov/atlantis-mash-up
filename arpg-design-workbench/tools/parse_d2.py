import re, sys, json, os, html
root = sys.argv[1]
def clean(x):
    x = re.sub(r'<br\s*/?>', ' / ', x, flags=re.I)
    x = re.sub(r'<[^>]+>', ' ', x)
    x = html.unescape(x).replace('\xa0', ' ')
    x = re.sub(r'\s+', ' ', x).strip(' /')
    x = re.sub(r'\s*/\s*/\s*', ' / ', x)
    return x
out = []
for tier in ['normal', 'exceptional', 'elite']:
    for fn in sorted(os.listdir(os.path.join(root, tier))):
        t = open(os.path.join(root, tier, fn), encoding='latin-1').read()
        m = re.search(r'<!--- MAIN CONTENT[\s\S]*', t); t = m.group(0) if m else t
        tm = re.search(r'<center>\s*<b>(.*?)</b>', t, re.I); title = clean(tm.group(1)) if tm else fn.replace('.shtml','')
        for tb in re.findall(r'<table[^>]*>((?:(?!<table)[\s\S])*?)</table>', t, re.I):
            rows = re.findall(r'<tr[^>]*>([\s\S]*?)</tr>', tb, re.I)
            if not rows: continue
            heads = [clean(re.sub(r'^[^>]*>', '', h)) for h in re.split(r'<th', rows[0], flags=re.I)[1:]]
            if len(heads) < 3: continue
            group = heads[0]
            for r in rows[1:]:
                cells = [clean(re.sub(r'^[^>]*>', '', c)) for c in re.split(r'<td', r, flags=re.I)[1:]]
                if len(cells) != len(heads) or not cells[0]: continue
                stats = {}
                for h, c in zip(heads[1:], cells[1:]):
                    if c and c != '-': stats[h] = c
                out.append({'name': cells[0], 'category': title, 'group': group, 'tier': tier.capitalize(),
                            'stats': stats, 'source': 'https://classic.hiveworkshop.com/diablo2exp/items/' + tier + '/' + fn})
json.dump(out, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print(len(out))
from collections import Counter
print(Counter(o['category'] for o in out).most_common(80))
print(json.dumps(out[0], ensure_ascii=False)); print(json.dumps([o for o in out if 'Armor' in o['category']][0], ensure_ascii=False))
print(sorted(set(k for o in out for k in o['stats'])))
