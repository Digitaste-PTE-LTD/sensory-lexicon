"""Interface texts, flavour and source names, cuisines and card notes of each lexicon language: site/data/i18n-<code>.json.
Reads data/i18n/<code>/ui.json, structure.json, items.json, phrases.json, cuisines.json and cards*.jsonl. French also uses the older fr_*.json files
(its interface words are in app.js). Whatever is missing falls back to English on the page."""
import json, glob, os, re, collections
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); I = os.path.join(R, 'data', 'i18n'); D = os.path.join(R, 'site', 'data')
def load(p):
    try: return json.load(open(p, encoding='utf-8'))
    except Exception: return {}
for old in glob.glob(os.path.join(D, 'fr*.json')): os.remove(old)
rep = []
for c in 'fra jpn kor deu spa ita por rus arb hin tur ind tha'.split():
    F = os.path.join(I, c); o = {k: load(os.path.join(F, k + '.json')) for k in ('ui', 'structure', 'items', 'phrases', 'cuisines')}
    if c == 'fra':
        o['structure'] = o['structure'] or load(os.path.join(I, 'fr_structure.json')); o['items'] = {**load(os.path.join(I, 'fr_items.json')), **o['items']}
        o['cuisines'] = o['cuisines'] or {k: v for k, v in load(os.path.join(I, 'fr_cuisines.json')).items() if k.startswith('cui:fra')}
    o['items'] = {**o['items'], **load(os.path.join(F, 'items_new.json'))}; o['items'].update(load(os.path.join(F, 'items_foods.json'))); o['items'].update(load(os.path.join(F, 'items_foods2.json'))); o['items'].update(load(os.path.join(F, 'items_foods3.json'))); o['uix'] = {**load(os.path.join(F, 'ui_foods.json')), **load(os.path.join(I, 'unnamed.json')).get(c, {}), **load(os.path.join(I, 'biology.json')).get(c, {}), **load(os.path.join(I, 'layer.json')).get(c, {})}; o['foods'] = {**load(os.path.join(F, 'foods.json')), **load(os.path.join(F, 'foods_gap.json'))}
    for k, v in load(os.path.join(F, 'structure_foods.json')).items(): o['structure'][k] = {**o['structure'].get(k, {}), **v}
    if c == 'fra': o['cuisines'] = {**{k: v for k, v in load(os.path.join(I, 'fr_cuisines.json')).items() if k.startswith('cui:fra')}, **o['cuisines']}
    o['cards'] = {}
    for p in sorted(glob.glob(os.path.join(F, 'cards*.jsonl'))):
        for l in open(p, encoding='utf-8'):
            try: x = json.loads(l); o['cards'][x.pop('id')] = x
            except Exception: pass
    o = {k: v for k, v in o.items() if v}
    json.dump(o, open(os.path.join(D, f'i18n-{c}.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    rep.append(c + ' ' + ' '.join(f'{k}:{len(v)}' for k, v in o.items()))
print('interface:', '; '.join(rep))
