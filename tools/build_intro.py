"""Puts the introductions and the local presence of the foods into the site: site/data/intro-<code>.json (id -> text) for every language that has them,
`loc` on each food in anchors.json (15 digits, order below) and the list `intro` of languages with introductions.
Reads data/intro/done/*.jsonl (Chinese and English, with presence) and data/intro/<code>/*.jsonl ({"i","t"}) for the other languages."""
import json, os, glob
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(R, 'site', 'data'); S = os.path.join(R, 'data', 'intro')
LOCS = 'cmn eng jpn kor spa fra ita hin arb ind tha por rus deu tur'.split()
def rows(p):
    for f in sorted(glob.glob(p)):
        for l in open(f, encoding='utf-8'):
            if l.strip(): yield json.loads(l)
A = json.load(open(os.path.join(D, 'anchors.json'), encoding='utf-8')); N = {i['id']: i for i in A['items']}; T = {'cmn': {}, 'eng': {}}
# Chinese names that meant something else than the English name (found while the introductions were written, Dec 2026)
FIX = {'fd1162': '独行菜是十字花科的小型香草，和生在水里的水芹不同。叶小而软，带辛辣的胡椒味，英国人在苗期剪下夹鸡蛋三明治，土耳其人拿来拌沙拉。',
 'it0422': '果实大、皮厚而凹凸不平的柑橘，果肉少，汁也不多，是柠檬的亲本之一。香气清甜带花香，厚皮多用来糖渍或泡茶。',
 'it0877': '北美的平铺白珠树，杜鹃花科矮灌木，叶子常绿，结红色小果，和观赏的冬青树无关。它的油含水杨酸甲酯，用于口香糖和根汁汽水，气味清凉带甜。',
 'fd3098': '日本和韩国吃的一种菊科植物，食用的是长长的叶柄。要先焯水、剥皮、泡去涩味，再用酱油和高汤煮，口感清脆，带芹菜似的微苦。'}
ZH = {'it0451': '甜橙醛', 'it0834': '己醛', 'it1266': '石竹烯', 'fd0725': '巴西莓果泥', 'fd1027': '土豆炖鸡', 'fd1162': '独行菜', 'it0422': '香橼', 'fd0851': '椰枣糖蜜', 'it0877': '平铺白珠', 'fd3098': '蜂斗菜'}
for k, z in ZH.items():
    if k in N: N[k]['zh'] = z
for k, z in {'fd0799': 'stir-fried sweet potato leaves'}.items(): N[k]['en'] = z
for i in A['items']: i.pop('loc', None)
for o in rows(os.path.join(S, 'done', '*.jsonl')):
    if o['i'] not in N: continue
    T['cmn'][o['i']], T['eng'][o['i']] = FIX.get(o['i'], o['z']), o['e']
    if o.get('l'): N[o['i']]['loc'] = o['l']
for c in LOCS[2:]:
    t = {o['i']: o['t'] for o in rows(os.path.join(S, c, '*.jsonl')) if o['i'] in N}
    if len(t) == len(T['eng']): T[c] = t          # a language goes in once every text is there
    elif t: print('  not complete yet:', c, len(t))
for c, t in T.items(): json.dump(t, open(os.path.join(D, f'intro-{c}.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
A['intro'] = list(T); json.dump(A, open(os.path.join(D, 'anchors.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('introductions:', {c: len(t) for c, t in T.items()}, 'presence:', sum('loc' in i for i in A['items']), 'of', sum(1 for i in A['items'] if i.get('f')))
print('absent / known / common:', {c: [sum(i['loc'][k] == q for i in A['items'] if 'loc' in i) for q in '012'] for k, c in enumerate(LOCS)})
