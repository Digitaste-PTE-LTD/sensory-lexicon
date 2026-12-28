#!/usr/bin/env python3
"""Flat tables for people who want the data without the site: dataset/*.csv, UTF-8, one header row.
usage:  python3 -I tools/export_dataset.py"""
import csv, json, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D, O = os.path.join(R, 'site', 'data'), os.path.join(R, 'dataset')
os.makedirs(O, exist_ok=True); rd = lambda f: json.load(open(os.path.join(D, f), encoding='utf-8'))
L = 'cmn eng jpn kor spa fra ita hin arb ind tha por rus deu tur'.split(); A = rd('anchors.json'); S = rd('sources.json')
I = {c: rd(f'i18n-{c}.json') for c in L if c not in ('cmn', 'eng')}; j = lambda x: '; '.join(map(str, x or []))
def table(name, head, rows):
    with open(os.path.join(O, name), 'w', encoding='utf-8', newline='') as f: w = csv.writer(f); w.writerow(head); n = 0; [w.writerow(r) for r in rows]
    print(name, sum(1 for _ in csv.reader(open(os.path.join(O, name), encoding='utf-8'))) - 1)
both = lambda d, k: (d or {}).get(k, '')
words, links, rel = [], [], []
for c in L:
    x = rd(f'lexicon-{c}.json')
    for w in (x if isinstance(x, list) else x['words']):
        nat = 'zh' if c == 'cmn' else 'en' if c == 'eng' else 'nat'
        basis = 'usage only' if all((S.get(k) or {}).get('k') for k in w['src']) else 'reference'
        words.append([w['id'], c, w['w'], j(w.get('alt')), w.get('rom', ''), w['pos'], j(w['mod']), w['how'], w['reg'], w['val'], both(w.get('gloss'), 'en'), both(w.get('gloss'), 'zh'), both(w['def'], nat), both(w['def'], 'en'), both(w['def'], 'zh'), both(w['ex'], nat), both(w['ex'], 'en'), both(w.get('note'), 'en'), both(w.get('region'), 'en'), w['equiv'], j(w.get('en_eq')), w['conf'], basis, j(w['src'])])
        links += [[w['id'], a['id'], a['rel'], 'flavour'] for a in w['anchors']] + [[w['id'], a['id'], a['rel'], 'item'] for a in w.get('items', [])]
        rel += [[w['id'], r['id'], r['t']] for r in w.get('rel', [])]
table('words.csv', 'id lang word variants romanisation pos senses built_as register valence gloss_en gloss_zh definition definition_en definition_zh example example_en note_en region_en english_equivalence english_nearest confidence basis sources'.split(), words)
table('word_links.csv', 'word_id target_id relation target_kind'.split(), links)
table('word_relations.csv', 'word_id other_id relation'.split(), rel)
def names(k, zh, en, part): return [zh if c == 'cmn' else en if c == 'eng' else ((I[c].get(part) or {}).get(k) if part == 'items' else ((I[c].get(part) or {}).get(k) or {}).get('n')) or '' for c in L]
table('flavours.csv', ['id', 'level', 'parent', 'description_en', 'description_zh'] + ['name_' + c for c in L],
      [[a['id'], 'dimension', a['domain'], both(a.get('desc'), 'en'), both(a.get('desc'), 'zh')] + names(a['id'], a['zh'], a['en'], 'structure') for a in A['axes']]
      + [[a['id'], 'subgroup', a['axis'], both(a.get('desc'), 'en'), both(a.get('desc'), 'zh')] + names(a['id'], a['zh'], a['en'], 'structure') for a in A['subs']])
king = {g: k for k, gs in A['bio'] for g in gs}
intro = {c: rd(f'intro-{c}.json') for c in A.get('intro', [])}; kd = {g: k for k, gs in A.get('dish', []) for g in gs}
table('foods.csv', ['id', 'layer', 'kingdom', 'group', 'dish_type', 'dish_kind', 'flavour_subgroup', 'made_of'] + ['name_' + c for c in L] + ['local_' + c for c in L] + ['intro_' + c for c in intro],
      [[i['id'], {'i': 'ingredient', 'd': 'dish'}.get(i.get('ly'), ''), king.get(i['bio'], ''), i['bio'], kd.get(i.get('dt'), ''), i.get('dt', ''), i['sub'], j(i.get('of'))] + names(i['id'], i['zh'], i['en'], 'items')
       + (list(i['loc']) if i.get('loc') else [''] * 15) + [intro[c].get(i['id'], '') for c in intro] for i in A['items'] if i.get('bio')])
ex = []
for c in L:
    for k, v in rd(f'exposure-{c}.json')['anchors'].items():
        x = v.get('exp') or {}; ex.append([c, k, v.get('cls', ''), x.get('lv', ''), x.get('pct', ''), x.get('v', ''), both(x.get('u'), 'en'), both(x.get('basis'), 'en'), x.get('kind', ''), x.get('n', '')])
table('exposure.csv', 'lang flavour_id class level percentile value unit measure kind regions'.split(), ex)
table('sources.csv', 'key citation url type licence'.split(), [[k, s['cite'], s.get('url', ''), s.get('type', ''), s.get('licence', '')] for k, s in S.items()])
# the download on the site: the tables without exposure.csv, whose sources are not all free for commercial use
import zipfile
VERSION = '0.9.5'; Z = os.path.join(R, 'site', 'download', f'atlas-of-sensory-words-{VERSION}.zip'); os.makedirs(os.path.dirname(Z), exist_ok=True)
README = f'''Atlas of sensory words, version {VERSION}, trial version
Author: Digitaste Pte. Ltd., Singapore. https://lexicon.digitaste.ai
Licence: CC BY-SA 4.0, details in LICENSE-DATA.md

UTF-8 CSV, one header row. If Excel shows wrong characters, open the file with Data, From text/CSV, and choose UTF-8.

words.csv           one row per word: definition, example, register, sources. Key: id
word_links.csv      word_id, target_id (a flavour or an item), relation
word_relations.csv  word_id, other_id, relation (synonym, opposite, part, see also)
flavours.csv        102 dimensions and 201 subgroups, named in 15 languages. Key: id
foods.csv           foods in two layers, ingredients by biological group and dishes by kind, named in 15 languages, with a short introduction. Key: id
                    dish_type and dish_kind are ids in flavours.csv. local_<language>: 2 common where the language is spoken, 1 known but not everyday, 0 absent,
                    where 0 means the name is a loan or a description. Introductions and local marks are not checked one by one yet
sources.csv         the sources, joined on key

confidence: high = the sense is in a reference, medium = the editor's judgement
basis: "usage only" = no dictionary or paper behind the word
Some target_id values are aroma sources and compounds, which are not foods. They are listed at
https://lexicon.digitaste.ai/data/anchors.json
Corrections from native speakers are very welcome: https://www.digitaste.ai/contact/. Definitions and examples are newly written, not copied from dictionaries.

Credit: Digitaste. Atlas of sensory words. Version {VERSION}. 2026. https://lexicon.digitaste.ai. CC BY-SA 4.0.
'''
with zipfile.ZipFile(Z, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as f:
    f.writestr('README.txt', README)
    for n in ('LICENSE-DATA.md', 'CITATION.cff'): f.write(os.path.join(R, n), n)
    for n in ('words', 'word_links', 'word_relations', 'flavours', 'foods', 'sources'): f.write(os.path.join(O, n + '.csv'), n + '.csv')
print(os.path.basename(Z), os.path.getsize(Z))
