#!/usr/bin/env python3
"""Validate lexicon / cuisine JSONL parts against the spec.
usage: python3 -I tools/validate.py <file.jsonl> [more files]
"""
import json, sys, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = json.load(open(os.path.join(ROOT, 'data', 'anchors.json'), encoding='utf-8'))
ANCH = {a['id'] for a in A['axes']} | {s['id'] for s in A['subs']} | {i['id'] for i in A['items']}
try:
    ANCH |= {a['id'] for a in json.load(open(os.path.join(ROOT, 'data', 'anchor_additions.json'), encoding='utf-8'))['axes']}
except Exception:
    pass
LATIN = {'eng', 'spa', 'fra', 'ita', 'por', 'deu', 'ind', 'tur', 'nld', 'vie', 'fil', 'swh', 'yor'}   # no romanization needed
NO_NAT = {'cmn', 'eng'}   # interface languages: the zh / en text is already the native text
POS = {'adj', 'noun', 'verb', 'ideophone', 'phrase', 'term'}
MOD = {'taste', 'chem', 'temp', 'texture', 'aroma', 'overall'}
REL = {'exact', 'close', 'broader', 'narrower', 'related'}
EQ = {'full', 'partial', 'none'}
VAL = {'+', '-', '0', '±'}
REG = {'everyday', 'professional', 'literary', 'colloquial', 'internet', 'regional'}
LREL = {'syn', 'ant', 'scale', 'comp', 'cf'}
HOW = {'abstract', 'source', 'compound', 'borrowed', 'ideophone', 'phrase', 'metaphor'}
DASH = re.compile('[—―]|——')


def bi(o, k, errs, req=True):
    v = o.get(k)
    if v is None:
        if req:
            errs.append(f'missing {k}')
        return
    if not (isinstance(v, dict) and isinstance(v.get('zh'), str) and isinstance(v.get('en'), str) and v['zh'].strip() and v['en'].strip()):
        errs.append(f'{k} must be {{"zh","en"}} with non-empty strings')


def anchors(o, errs, lo=1, hi=4):
    a = o.get('anchors')
    if not isinstance(a, list) or not (lo <= len(a) <= hi):
        errs.append(f'anchors must be a list of {lo} to {hi}')
        return
    for x in a:
        if x.get('id') not in ANCH:
            errs.append(f'unknown anchor {x.get("id")}')
        if x.get('rel') not in REL:
            errs.append(f'bad anchor rel {x.get("rel")}')


def word(o):
    e = []
    for k in ('id', 'lang', 'w'):
        if not isinstance(o.get(k), str) or not o[k].strip():
            e.append(f'missing {k}')
    lang = o.get('lang')
    if lang not in LATIN and (not isinstance(o.get('rom'), str) or not o['rom'].strip()):
        e.append('missing rom (romanization is required for non-Latin scripts)')
    if lang not in NO_NAT:
        for k in ('def', 'ex'):
            if not (isinstance(o.get(k), dict) and isinstance(o[k].get('nat'), str) and o[k]['nat'].strip()):
                e.append(f'{k}.nat missing (text in the word\'s own language)')
    if isinstance(o.get('id'), str) and isinstance(o.get('w'), str) and isinstance(o.get('lang'), str):
        if o['id'].split('#')[0] != f"{o['lang']}:{o['w']}":
            e.append('id must be <lang>:<w> (optionally #n)')
    if o.get('pos') not in POS:
        e.append(f'bad pos {o.get("pos")}')
    m = o.get('mod')
    if not isinstance(m, list) or not m or any(x not in MOD for x in m):
        e.append(f'bad mod {m}')
    bi(o, 'gloss', e); bi(o, 'def', e); bi(o, 'ex', e)
    bi(o, 'lit', e, False); bi(o, 'note', e, False); bi(o, 'region', e, False)
    anchors(o, e)
    if o.get('how') not in HOW:
        e.append(f'bad or missing how {o.get("how")} (abstract|source|compound|borrowed|ideophone|phrase|metaphor)')
    if o.get('equiv') not in EQ:
        e.append(f'bad equiv {o.get("equiv")}')
    if o.get('val') not in VAL:
        e.append(f'bad val {o.get("val")}')
    if o.get('reg') not in REG:
        e.append(f'bad reg {o.get("reg")}')
    if not isinstance(o.get('use'), list) or not o['use']:
        e.append('use must be a non-empty list')
    f = o.get('foods')
    if not isinstance(f, list) or not (2 <= len(f) <= 4) or any(not (isinstance(x, dict) and x.get('zh') and x.get('en')) for x in f):
        e.append('foods must be 2 to 4 {"zh","en"}')
    for r in o.get('rel') or []:
        if r.get('t') not in LREL or not isinstance(r.get('id'), str) or ':' not in r['id']:
            e.append(f'bad rel {r}')
    if not isinstance(o.get('src'), list) or not o['src']:
        e.append('src must be a non-empty list')
    if o.get('conf') not in ('high', 'medium'):
        e.append('conf must be high or medium')
    return e


def cuisine(o):
    e = []
    for k in ('id', 'lang', 'zh', 'en'):
        if not isinstance(o.get(k), str) or not o[k].strip():
            e.append(f'missing {k}')
    if o.get('lang') != 'cmn' and (not isinstance(o.get('nat'), str) or not o['nat'].strip()):
        e.append('missing nat (cuisine name in its own language)')
    if o.get('lang') not in LATIN and (not isinstance(o.get('rom'), str) or not o['rom'].strip()):
        e.append('missing rom')
    bi(o, 'group', e); bi(o, 'region', e); bi(o, 'desc', e); bi(o, 'motto', e, False)
    w = o.get('words')
    if not isinstance(w, list) or not (6 <= len(w) <= 18):
        e.append('words must be a list of 6 to 18')
    else:
        for x in w:
            if x.get('role') not in ('signature', 'common') or ':' not in str(x.get('id')):
                e.append(f'bad word ref {x}')
    anchors(o, e, 1, 6)
    d = o.get('dishes')
    if not isinstance(d, list) or not (2 <= len(d) <= 6):
        e.append('dishes must be a list of 2 to 6')
    else:
        for x in d:
            if not (x.get('zh') and x.get('en') and isinstance(x.get('words'), list)):
                e.append(f'bad dish {x.get("zh")}')
    if not isinstance(o.get('src'), list) or not o['src']:
        e.append('src must be a non-empty list')
    return e


def main():
    total = bad = 0
    for path in sys.argv[1:]:
        seen = set()
        for n, line in enumerate(open(path, encoding='utf-8'), 1):
            line = line.strip()
            if not line:
                continue
            total += 1
            try:
                o = json.loads(line)
            except Exception as ex:
                bad += 1
                print(f'{path}:{n}: invalid JSON: {ex}')
                continue
            errs = cuisine(o) if str(o.get('id', '')).startswith('cui:') else word(o)
            if DASH.search(line):
                errs.append('contains an em dash')
            if o.get('id') in seen:
                errs.append('duplicate id in file')
            seen.add(o.get('id'))
            if errs:
                bad += 1
                print(f'{path}:{n}: {o.get("id")}: ' + '; '.join(errs))
    print(f'{total} records, {bad} with errors')
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
