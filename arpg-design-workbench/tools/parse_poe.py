import re, sys, json, os, html
root = sys.argv[1]
def txt(x): return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', x))).strip()
out = []; seen = set()
for fn in sorted(os.listdir(root)):
    if not fn.endswith('.html'): continue
    page = fn[:-5]; t = open(os.path.join(root, fn), encoding='utf-8').read()
    for m in re.finditer(r'<a class="whiteitem ([A-Za-z]+)"[^>]*href="([^"]+)">([^<]+)</a><div>', t):
        cls, href, name = m.group(1), m.group(2), txt(m.group(3))
        body = t[m.end(): m.end() + 4000]
        end = body.find('<div class="col">')
        body = body[:end] if end > 0 else body[:2500]
        stats = {}
        for p in re.findall(r'<div class="property">([\s\S]*?)</div>', body):
            s = txt(p)
            if ':' in s: k, v = s.split(':', 1); stats[k.strip()] = v.strip()
            else: stats['Properties'] = (stats.get('Properties', '') + '; ' + s).strip('; ')
        req = re.search(r'<div class="requirements">([\s\S]*?)</div>', body)
        if req: stats['Requires'] = txt(req.group(1)).replace('Requires ', '')
        imp = [txt(x) for x in re.findall(r'<div class="implicitMod">([\s\S]*?)</div>', body)]
        if imp: stats['Implicit'] = '; '.join(imp)
        key = (cls, name)
        if key in seen: continue
        seen.add(key)
        out.append({'name': name, 'category': page.replace('_', ' '), 'group': cls, 'tier': '', 'stats': stats,
                    'source': 'https://poedb.tw/us/' + page})
json.dump(out, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
from collections import Counter
print(len(out)); print(Counter(o['category'] for o in out))
for c in ['One Hand Swords', 'Body Armours', 'Life Flasks', 'Rings']:
    print(json.dumps([o for o in out if o['category'] == c][:2], ensure_ascii=False))
print(sorted(Counter(k for o in out for k in o['stats']).items(), key=lambda x: -x[1])[:40])
