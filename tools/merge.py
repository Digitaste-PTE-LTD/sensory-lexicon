"""One card for one thing: entries that came into the base twice are joined after the layers and introductions are set.
KEEP takes the words, groups and links of the entry it replaces; ids that are gone are listed in data/merged.json (old id -> new id)."""
import json, os, glob, collections
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(R, 'site', 'data')
OUT = {'it0004': 'it1473', 'it0009': 'fd2009', 'it0010': 'fd2010', 'it1649': 'it0030', 'it0105': 'fd0689', 'it1636': 'it0109', 'it1256': 'it0154', 'it1199': 'it0180',
       'it1201': 'it0196', 'it0876': 'it0201', 'it1517': 'it0255', 'it0299': 'it0317', 'it1447': 'it0342', 'fd0725': 'fd0731', 'it0319': 'it0830', 'it1515': 'it1513', 'it1532': 'it0029', 'it0837': 'itx100'}
NAME = {'it1474': {'zh': '甘蔗糖'}, 'it0342': {'zh': '贝果（百吉饼）'}, 'it0337': {'en': 'QQ candy'}, 'it1450': {'en': 'baked meringue'}}      # near namesakes that are not the same thing get a name of their own
rd = lambda p: json.load(open(p, encoding='utf-8'))
def wr(p, o): json.dump(o, open(p, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
def uniq(l): return list(dict.fromkeys(l))
p = os.path.join(D, 'anchors.json'); A = rd(p); N = {i['id']: i for i in A['items']}; done = []
for a, b in OUT.items():
    if a not in N: continue
    x, y = N[a], N[b]; own = y['sub'].split('.')[0]
    also = [g for g in uniq(y.get('also', []) + [x['sub'].split('.')[0]] + x.get('also', [])) if g != own]
    if also: y['also'] = also
    if x.get('of') and not y.get('of'): y['of'] = x['of']
    if x.get('loc') and y.get('loc'): y['loc'] = ''.join(max(q) for q in zip(x['loc'], y['loc']))
    done.append(a)
A['items'] = [i for i in A['items'] if i['id'] not in OUT]
for i in A['items']:
    i.update(NAME.get(i['id'], {}))
    if i.get('of'): i['of'] = [g for g in uniq(OUT.get(g, g) for g in i['of']) if g != i['id']]
    if i.get('kind'):
        k = OUT.get(i['kind'], i['kind'])
        if k == i['id']: del i['kind']
        else: i['kind'] = k
wr(p, A); RANK = {'names': 0, 'cause': 1, 'said_of': 2}; moved = 0
for f in glob.glob(os.path.join(D, 'lexicon-*.json')):
    L = rd(f)
    for w in L:
        for k in ('items', 'anchors'):
            if not any(a['id'] in OUT for a in w.get(k) or []): continue
            m = {}
            for a in w[k]:
                a = {**a, 'id': OUT.get(a['id'], a['id'])}; o = m.get(a['id'])
                if o is None or RANK.get(a.get('rel'), 3) < RANK.get(o.get('rel'), 3): m[a['id']] = a
            w[k] = list(m.values()); moved += 1
    wr(f, L)
for f in glob.glob(os.path.join(D, 'intro-*.json')): t = rd(f); wr(f, {k: v for k, v in t.items() if k not in OUT})
wr(os.path.join(R, 'data', 'merged.json'), OUT)
print('merged', len(done), 'entries;', len(A['items']), 'left,', sum(1 for i in A['items'] if i.get('f')), 'foods; words re-linked', moved)
