#!/usr/bin/env python3
"""Build the exposure layer for one language from the Global sensory atlas (sensorydb.org) layers
and classify every flavour anchor by exposure x how the language names it.
usage: python3 -I tools/build_exposure.py cmn
Reads site/data/lexicon-<lang>.json (run tools/build_data.py first)."""
import json, os, sys, statistics
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(ROOT, *a)
lang = sys.argv[1] if len(sys.argv) > 1 else 'cmn'
J = lambda p: json.load(open(p, encoding='utf-8'))

A = J(P('data', 'anchors.json'))
axes = {a['id']: a for a in A['axes']}
subs = {s['id']: s for s in A['subs']}
RS = J(P('data', 'sensorydb', 'regions_source.json'))['regions']
ridx = {r['id']: i for i, r in enumerate(RS)}
regs = J(P('data', 'language_regions.json'))[lang]
rix = [ridx[r] for r in regs]

import bisect
def level(v, col, floor=0.0):
    """World-relative level: 0 almost none, 1 below typical, 2 typical, 3 high."""
    if v is None:
        return None, None
    col = sorted(x for x in col if x is not None)
    pct = bisect.bisect_left(col, v) / len(col) if col else 0.5
    med = col[len(col) // 2] if col else 0
    # bottom of the ranking alone is not absence: it also has to be a small fraction of the typical amount
    if v <= floor or (pct < 0.10 and v < 0.2 * med):
        lv = 0
    elif pct < 0.40:
        lv = 1
    elif pct < 0.75:
        lv = 2
    else:
        lv = 3
    return lv, round(pct, 2)

_o = J(P('data', 'exposure_overrides.json'))
OVR = dict(_o.get('*', {}), **_o.get(lang, {}))
# a source that is close to zero in nine regions out of ten was never really measured by the supply tables
ZERO = {'zh': '供给表在这里的读数为零，多半是没有上报，不能说明没有接触过，因此按未知处理。', 'en': 'The supply table reads zero here, most likely unreported rather than absent, so exposure is treated as unknown.'}
def unmeasured(col, floor=0.1):
    col = sorted(x for x in col if x is not None)
    return not col or col[int(len(col) * .9)] < floor
UNM = {'zh': '供给表没有单独统计这类食材，几乎所有地区都接近零，因此按未知处理。', 'en': 'The supply tables do not count these foods separately and read close to zero almost everywhere, so exposure is treated as unknown.'}
def region_mean(row_iter):
    vals = [v for v in row_iter if v is not None]
    return statistics.mean(vals) if vals else None

def agg(vals):
    vals = [v for v in vals if v is not None]
    if not vals:
        return None
    return {'mean': statistics.mean(vals), 'min': min(vals), 'max': max(vals), 'n': len(vals)}

def rnd(x):
    return None if x is None else (round(x, 4) if abs(x) < 1 else round(x, 2) if abs(x) < 100 else round(x))

out = {}
unmatched = []

# ---- aroma: FAOSTAT-type supply per person per day, by aroma subfamily
AR = J(P('data', 'sensorydb', 'layer_aroma.json'))
sub_by_zh = {}
for s in A['subs']:
    if axes[s['axis']]['domain'] == 'aroma':
        sub_by_zh.setdefault(s['zh'], []).append(s['id'])
bins = AR['meta']['bins']
for j, s in enumerate(AR['subs']):
    ids = sub_by_zh.get(s['zh'], [])
    if len(ids) != 1:
        unmatched.append(('aroma', s['zh'], s['en'], ids)); continue
    a = agg([AR['val'][i][j] for i in rix if AR['val'][i]])
    if not a:
        continue
    if unmeasured([r[j] for r in AR['val'] if r]):
        out[ids[0]] = {'lv': None, 'why': UNM, 'kind': 'proxy'}
        continue
    if a['mean'] < 0.001:   # a flat zero is a food the table never reports there (yoghurt in India or Japan), not proof of absence
        out[ids[0]] = {'lv': None, 'why': ZERO, 'kind': 'proxy'}
        continue
    # spices are used by the pinch: a few hundredths of a gram a day is ordinary use, so their floor is lower
    fl = 0.005 if ids[0].split('.')[0] in ('ax55', 'ax56') else 0.05
    lv, pct = level(a['mean'], [r[j] for r in AR['val'] if r], fl)
    out[ids[0]] = {'lv': lv, 'pct': pct, 'v': rnd(a['mean']), 'lo': rnd(a['min']), 'hi': rnd(a['max']), 'n': a['n'],
                   'u': {'zh': '克/人/日', 'en': 'g per person per day'},
                   'basis': {'zh': '这类食材的人均供给', 'en': 'supply of these foods per person'}, 'kind': 'proxy'}

# ---- taste and chemesthesis: one reading per axis where the atlas has one
TA = J(P('data', 'sensorydb', 'layer_taste.json'))
ax_by_zh = {a['zh']: a['id'] for a in A['axes']}
for j, s in enumerate(TA['subs']):
    if 'bins' not in s:
        continue
    aid = ax_by_zh.get(s['zh'])
    if not aid:
        unmatched.append(('taste', s['zh'], s['en'], s['id'])); continue
    a = agg([TA['val'][i][j] for i in rix if TA['val'][i]])
    if not a:
        continue
    lv, pct = level(a['mean'], [r[j] for r in TA['val'] if r])
    out[aid] = {'lv': lv, 'pct': pct, 'v': rnd(a['mean']), 'lo': rnd(a['min']), 'hi': rnd(a['max']), 'n': a['n'],
                'u': {'zh': s['u'][0], 'en': s['u'][1]},
                'basis': {'zh': s['rd'][0] + '，' + s['ms'][0], 'en': s['rd'][1] + ', ' + s['ms'][1]}, 'kind': s['kind']}

# ---- texture: number of documented regional foods described with that texture
TX = J(P('data', 'sensorydb', 'layer_texture.json'))
tb = TX['meta']['bins']
sal = {}
for j, s in enumerate(TX['subs']):
    zh = s['zh'].split('：')[0]
    aid = ax_by_zh.get(zh)
    if not aid:
        unmatched.append(('texture', s['zh'], s['en'], s['id'])); continue
    vals = [(TX['val'][i][j] or 0) if TX['val'][i] else 0 for i in rix]
    sal[aid] = sal.get(aid, 0) + sum(vals) / len(vals)

# ---- how the language names each anchor
W = J(P('site', 'data', f'lexicon-{lang}.json'))
DED = {'abstract', 'compound', 'ideophone', 'metaphor'}
direct = {}
_u = J(P('data', 'unsettled.json'))
FREE = set(_u['ids']) | set(_u['not_naming']['ids'])   # said, but formed freely from the source: no evidence of a settled word
for w in W:
    if w['id'] in FREE:
        continue
    for a in w['anchors']:
        if a['rel'] == 'related':
            continue
        direct.setdefault(a['id'], []).append(w)
def words_for(aid):
    ws = list(direct.get(aid, []))
    if aid in axes:
        for s in A['subs']:
            if s['axis'] == aid:
                ws += direct.get(s['id'], [])
    seen, res = set(), []
    for w in ws:
        if w['id'] not in seen:
            seen.add(w['id']); res.append(w)
    return res

# coverage: what the lexicographers found when they looked at every anchor 
COV = {}
import glob
for f in sorted(glob.glob(P('data', 'coverage', f'{lang}_*.json'))):
    if f.endswith('_inv.json') and lang not in open(P('data', 'inventory', 'DONE')).read().split():
        continue
    COV.update(J(f))
byid = {w['id']: w for w in W}
anchors = {}
stats = {}
for aid in list(axes) + list(subs):
    ws = words_for(aid)
    hows = {}
    for w in ws:
        h = w.get('how', 'abstract')
        hows[h] = hows.get(h, 0) + 1
    if any(h in DED for h in hows):
        name = 'dedicated'
    elif 'source' in hows or 'phrase' in hows:
        name = 'source'
    elif 'borrowed' in hows:
        name = 'borrowed'
    else:
        name = 'none'
    cov = (COV.get(aid) or {}).get('status')
    # words the lexicographer judged to name this flavour count even when the card's mapping is looser.
    # `source_only` means only a free pattern (smell of X) exists: that is not a settled word, so it stays 'none'.
    if name == 'none' and cov == 'word':
        hs = {byid[x].get('how') for x in COV[aid].get('words', []) if x in byid}
        name = 'dedicated' if hs & DED else 'source' if hs & {'source', 'phrase'} else 'borrowed' if 'borrowed' in hs else 'none'
    if '-c' in sys.argv and cov in ('source_only', 'none') and name != 'none':
        print('conflict', aid, cov, name, [w['id'] + ':' + w.get('how', '') for w in ws][:5], (COV[aid].get('note') or '')[:90])
    checked = not COV or cov not in (None, 'unsure') or name != 'none'
    e = out.get(aid)
    if e and aid in OVR:
        e = dict(e, lv=None, why=OVR[aid])
    lv = e['lv'] if e else None
    if lv is None or not checked:
        cls = 'unknown-named' if name != 'none' else 'unknown-none'
    elif lv >= 1:
        cls = {'dedicated': 'exposed-dedicated', 'source': 'exposed-source', 'borrowed': 'exposed-source', 'none': 'exposed-none'}[name]
    else:
        cls = 'low-named' if name != 'none' else 'low-none'
    rec = {'name': name if checked else 'unsure', **({'pattern': 1} if cov == 'source_only' and name == 'none' else {}), 'cls': cls, 'words': len(ws), 'how': hows}
    if e:
        rec['exp'] = e
    if sal.get(aid):
        rec['sal'] = round(sal[aid], 1)
    anchors[aid] = rec
    stats[cls] = stats.get(cls, 0) + 1

res = {
    'lang': lang,
    'source': {'zh': '全球感官图鉴 v0.8.1', 'en': 'Global sensory atlas v0.8.1', 'url': 'https://sensorydb.org'},
    'regions': [{'id': r, 'zh': RS[ridx[r]]['zh'], 'en': RS[ridx[r]]['en']} for r in regs],
    'levels': {'zh': ['几乎没有', '偏少', '常见', '很多'], 'en': ['Almost none', 'Below typical', 'Typical', 'High']},
    'level_note': {'zh': '相对全球各风味区的水平。数值多为代理指标，仅作参考。', 'en': 'Relative to all flavour regions worldwide. Most figures are proxies and only indicative.'},
    'salience_note': {'zh': '地方食品规范中写到这种质地的食品数，每个风味区的平均值。它反映的是用词，不是接触多少。', 'en': 'Regional foods whose specifications name this texture, mean per flavour region. It reflects wording, not exposure.'},
    'classes': {
        'exposed-dedicated': {'zh': '常接触，有专门的词', 'en': 'Exposed, with a dedicated word', 'en2': 'Well known, with a word of its own'},
        'exposed-source': {'zh': '常接触，借来源命名', 'en': 'Exposed, named by its source', 'en2': 'Well known, named after its source'},
        'exposed-none': {'zh': '常接触，没有固定的词', 'en': 'Exposed, no settled word', 'en2': 'Well known, no settled word'},
        'low-none': {'zh': '很少接触，也没有词', 'en': 'Almost no exposure, no word', 'en2': 'Rarely met, no word'},
        'low-named': {'zh': '很少接触，却有词', 'en': 'Almost no exposure, yet a word', 'en2': 'Rarely met, yet there is a word'},
        'unknown-named': {'zh': '接触多少未知，有词', 'en': 'Exposure unknown, has a word', 'en2': 'Not known how often it is met, has a word'},
        'unknown-none': {'zh': '接触多少未知，没有固定的词', 'en': 'Exposure unknown, no settled word', 'en2': 'Not known how often it is met, no settled word'}},
    'anchors': anchors,
}
json.dump(res, open(P('site', 'data', f'exposure-{lang}.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('exposure values for', len(out), 'anchors;', 'unmatched', unmatched)
print('classes', stats)
if '-v' in sys.argv:
    for aid, r in anchors.items():
        if 'exp' in r:
            nm = (axes.get(aid) or subs.get(aid))['zh']
            print(aid, nm, 'lv', r['exp']['lv'], 'pct', r['exp'].get('pct'), 'v', r['exp'].get('v'), '|', r['cls'], r['how'])
