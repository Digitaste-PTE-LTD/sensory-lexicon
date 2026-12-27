#!/usr/bin/env python3
"""Merge the parts of every language into the site data files.
usage: python3 -I tools/build_data.py [lang ...]     (default: every language that has a lexicon part)
A language goes live when it has word cards and a cuisine file. Anchors that languages added to the
base come from data/anchor_additions.json; its `remap` moves words onto them (ids or bare Mandarin headwords).
"""
import json, glob, os, sys, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(ROOT, *a)
PRIORITY = ['cmn_taste', 'cmn_texture', 'cmn_aroma', 'cmn_cuisine_terms', 'cuisines_cmn']

def load_jsonl(path):
    out = []
    for line in open(path, encoding='utf-8'):
        line = line.strip()
        if line:
            out.append(json.loads(line))
    return out

HOLD = set((os.environ.get('LEX_HOLD') or '').split(','))      # languages whose extension is still being written
INV = set(open(P('data', 'inventory', 'DONE'), encoding='utf-8').read().split()) if os.path.exists(P('data', 'inventory', 'DONE')) else set()   # languages whose inventory cards are finished
ALT = json.load(open(P('data', 'alt_additions.json'), encoding='utf-8')) if os.path.exists(P('data', 'alt_additions.json')) else {}
CMN_SRC = {'taste', 'texture', 'aroma', 'cuisine'}
ADD = json.load(open(P('data', 'anchor_additions.json'), encoding='utf-8'))
ANC = json.load(open(P('data', 'anchors.json'), encoding='utf-8'))
ANC['domains'] += ADD['domains']
ANC['axes'] += ADD['axes']
# concrete items (mostly compounds) that the word-to-item mapping found missing; ids stay stable because the
# registry data/items/registry.json is only ever appended to
_regp = P('data', 'items', 'registry.json')
REG = json.load(open(_regp, encoding='utf-8')) if os.path.exists(_regp) else {}
_add = {}
for f in sorted(glob.glob(P('data', 'items', 'additions_*.jsonl'))):
    for line in open(f, encoding='utf-8'):
        if line.strip():
            o = json.loads(line); _add.setdefault(o['key'], o)
SAME = {'new:2-ethoxyhexa-3-5-diene': 'new:2-ethoxy-3-5-hexadiene'}        # one compound under two keys
for _a, _b in SAME.items():
    if _a in _add and _b in _add:
        del _add[_a]
_name = {}
for i in ANC['items']:
    _name.setdefault(i['en'].strip().lower(), i['id'])
    if i['id'] == 'it0169':
        i['tag'] = 0      # Scoville is a scale, not a compound
ITEM = {}
for k, o in _add.items():
    e = o['en'].strip().lower()
    if e in _name:
        ITEM[k] = _name[e]; continue
    if k not in REG:
        REG[k] = 'itx%03d' % (len(REG) + 1)
    ITEM[k] = _name[e] = REG[k]
    ANC['items'].append({'id': REG[k], 'sub': o['sub'], 'zh': o['zh'], 'en': o['en'], 'tag': o.get('tag', 2), 'added': 1})
json.dump(REG, open(_regp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for _a, _b in SAME.items():
    if _b in ITEM:
        ITEM.setdefault(_a, ITEM[_b])
import importlib.util as _iu
_sp = _iu.spec_from_file_location('foods', P('tools', 'foods.py')); foods = _iu.module_from_spec(_sp); _sp.loader.exec_module(foods)
MOVE, FOODID = foods.apply(ANC)                                  # food first: things only, one node each, everyday foods added
_ids = {i['id'] for i in ANC['items']}
WITEM = {}
for f in sorted(glob.glob(P('data', 'items', '*.jsonl'))):
    if not os.path.basename(f).startswith('additions_') and os.path.basename(f)[:3] not in HOLD:
        for line in open(f, encoding='utf-8'):
            if line.strip():
                o = json.loads(line); WITEM[o['id']] = o['items']
ANC['source'] = 'Flavour sources and stimuli. Seeded from the Digitaste ID descriptor set; languages may add anchors.'
SRC_ALL = {}


def dump_lines(path, arr):
    with open(path, 'w', encoding='utf-8') as f:
        f.write('[\n' + ',\n'.join(json.dumps(o, ensure_ascii=False, separators=(',', ':')) for o in arr) + '\n]\n')


def langs_with_parts():
    out = set()
    for p in glob.glob(P('data', 'parts', '*.jsonl')):
        b = os.path.basename(p)
        if not b.startswith(('_', 'work_', 'cuisines_')):
            out.add(b.split('_')[0])
    return sorted(out)


def build(lang):
    parts = [p for p in glob.glob(P('data', 'parts', lang + '_*.jsonl')) if not (lang in HOLD and '_ext_' in p) and not ('_inv_' in p and lang not in INV)] + [p for p in [] + glob.glob(P('data', 'parts', f'cuisines_{lang}.jsonl'))]
    key = lambda p: (PRIORITY.index(os.path.basename(p)[:-6]) if os.path.basename(p)[:-6] in PRIORITY else 99, p)
    parts.sort(key=key)
    words, cuisines, dup = {}, {}, []
    for p in parts:
        for o in load_jsonl(p):
            o['_part'] = os.path.basename(p)[:-6]
            tgt = cuisines if o['id'].startswith('cui:') else words
            if o['id'] in tgt:
                k = tgt[o['id']]
                dup.append((o['id'], k['_part'], o['_part']))
                if not o['id'].startswith('cui:'):
                    for m in o.get('mod', []):
                        if m not in k['mod']:
                            k['mod'].append(m)
                    have = {a['id'] for a in k['anchors']}
                    for a in o.get('anchors', []):
                        if a['id'] not in have and len(k['anchors']) < 4:
                            k['anchors'].append(a); have.add(a['id'])
                    for f in ('use', 'src'):
                        for x in o.get(f, []):
                            if x not in k[f]:
                                k[f].append(x)
                    hr = {(r['t'], r['id']) for r in k.get('rel') or []}
                    for r in o.get('rel') or []:
                        if (r['t'], r['id']) not in hr:
                            k.setdefault('rel', []).append(r)
                continue
            tgt[o['id']] = o

    report = collections.defaultdict(list)
    # references to a homograph's bare id (cmn:面) resolve to its numbered card (cmn:面#2) when only that exists
    alias = {}
    for wid in words:
        base = wid.split('#')[0]
        if base != wid and base not in words:
            alias.setdefault(base, wid)
    fix = lambda i: alias.get(i, i)
    for w in words.values():
        for r in w.get('rel') or []:
            r['id'] = fix(r['id'])
    for c in cuisines.values():
        for x in c['words']:
            x['id'] = fix(x['id'])
        for d in c['dishes']:
            d['words'] = [fix(x) for x in d['words']]
    for w in words.values():
        keep = []
        for r in w.get('rel') or []:
            if r['id'] in words and r['id'] != w['id']:
                keep.append(r)
            else:
                report['rel target missing'].append(f"{w['id']} -> {r['id']}")
        if keep:
            w['rel'] = keep
        else:
            w.pop('rel', None)
        w['use'] = [u for u in w['use'] if not u.startswith('cuisine:') or u[8:] in cuisines] or ['general']
    for w in list(words.values()):
        for r in w.get('rel') or []:
            if r['t'] in ('syn', 'ant'):
                o = words[r['id']]
                if not any(x['t'] == r['t'] and x['id'] == w['id'] for x in o.get('rel') or []):
                    o.setdefault('rel', []).append({'t': r['t'], 'id': w['id']})
    for c in cuisines.values():
        ok = []
        for x in c['words']:
            if x['id'] in words:
                ok.append(x)
            else:
                report['cuisine word missing'].append(f"{c['id']} -> {x['id']}")
        c['words'] = ok
        for d in c['dishes']:
            miss = [x for x in d['words'] if x not in words]
            for x in miss:
                report['dish word missing'].append(f"{c['id']} {d['zh']} -> {x}")
            d['words'] = [x for x in d['words'] if x in words]

    src = {}
    own = [p for p in glob.glob(P('data', 'parts', 'sources_*.json')) if (os.path.basename(p).split('_')[1].split('.')[0] == lang or (lang == 'cmn' and os.path.basename(p).split('_')[1].split('.')[0] in CMN_SRC))]
    for p in sorted(glob.glob(P('data', 'sources*.json'))) + sorted(own):
        src.update(json.load(open(p, encoding='utf-8')))
    used = set()
    for o in list(words.values()) + list(cuisines.values()):
        for k in o['src']:
            used.add(k)
            if k not in src:
                report['source key missing'].append(f"{o['id']} -> {k}")

    for w in words.values():
        more = [x for x in ALT.get(lang, {}).get(w['w'], []) if x not in (w.get('alt') or []) and x != w['w'] and lang + ':' + x not in words]
        if more:
            w['alt'] = (w.get('alt') or []) + more
        its, seen = [], set()
        for a in WITEM.get(w['id'], w.get('items') or []):
            j = ITEM.get(a['id'], a['id']); j = MOVE.get(j, j)
            if j is None:
                continue
            if j in _ids and j not in seen:
                seen.add(j); its.append({'id': j, 'rel': a['rel']})
            elif j not in _ids:
                report['item missing'].append(f"{w['id']} -> {a['id']}")
        for x in w.get('foods') or []:                            # the typical foods of a card are links too, where the base has the food
            j = foods.find(FOODID, x.get('en') or '')
            if j and j not in seen:
                seen.add(j); its.append({'id': j, 'rel': 'said_of'})
        if its:
            w['items'] = its[:10]
        else:
            w.pop('items', None)
    for o in list(words.values()) + list(cuisines.values()):
        o.pop('_part', None)
    # one registry for all languages: a key that means something else in another language gets a language prefix
    ren = {}
    for k in used:
        if k in src:
            if k in SRC_ALL and SRC_ALL[k].get('cite') != src[k].get('cite'):
                ren[k] = f'{lang}.{k}'
            SRC_ALL[ren.get(k, k)] = src[k]
    for o in list(words.values()) + list(cuisines.values()):
        o['src'] = [ren.get(k, k) for k in o['src']]
    remapped = 0
    for ax, spec in ADD['remap'].items():
        for hw in spec['words'] + spec.get('second', []):
            full = hw if ':' in hw else 'cmn:' + hw
            if not full.startswith(lang + ':'):
                continue
            w = words.get(full) or words.get(alias.get(full, ''))
            if not w:
                report['remap word missing'].append(f'{ax} <- {hw}'); continue
            new = {'id': ax, 'rel': spec['rel']}
            rest = [a for a in w['anchors'] if a['id'] != ax]
            if hw in ADD.get('keep_first', []) or hw in spec.get('second', []):
                w['anchors'] = (rest[:1] + [new] + rest[1:])[:4]
            else:
                w['anchors'] = ([new] + rest)[:3]
            remapped += 1
    print('remapped to language-added anchors:', remapped)
    wl = sorted(words.values(), key=lambda o: o['id'])
    cl = sorted(cuisines.values(), key=lambda o: o['id'])
    dump_lines(P('site', 'data', f'lexicon-{lang}.json'), wl)
    dump_lines(P('site', 'data', f'cuisines-{lang}.json'), cl)
    print(f'== {lang}: {[os.path.basename(p) for p in parts]}')
    print(f'words {len(wl)}, cuisines {len(cl)}, duplicates merged {len(dup)}: {dup[:12]}')
    for k, v in report.items():
        print(f'-- {k}: {len(v)}  {v[:12]}')
    return len(wl), len(cl)


os.makedirs(P('site', 'data'), exist_ok=True)
json.dump(ANC, open(P('site', 'data', 'anchors.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
want = ['cmn'] + [l for l in langs_with_parts() if l != 'cmn' and (len(sys.argv) < 2 or l in sys.argv[1:])]
done = {l: build(l) for l in want}
langs = json.load(open(P('data', 'languages.json'), encoding='utf-8'))
for l in langs:
    if l['code'] in done:
        n, c = done[l['code']]
        if n and c:
            l['status'] = 'live'; l['words'] = n; l['cuisines'] = c
dump_lines(P('site', 'data', 'languages.json'), langs)
json.dump(SRC_ALL, open(P('site', 'data', 'sources.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
