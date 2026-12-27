"""Applies the corrections of the second reading (data/review/<code>/fixes.tsv) to the built files. Runs last but for the fonts."""
import json, os, glob, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(R, 'site', 'data'); tot = [0, 0]; bad = []
KNOWN = {'fr': 'fra'}
for p in sorted(glob.glob(os.path.join(R, 'data', 'review', '*', 'fixes.tsv'))):
    c = p.split(os.sep)[-2]; lf = os.path.join(D, f'lexicon-{c}.json'); L = json.load(open(lf, encoding='utf-8')); B = {x['id']: x for x in L}
    xf = os.path.join(D, f'i18n-{c}.json'); X = json.load(open(xf, encoding='utf-8')) if os.path.exists(xf) else None; own = {'cmn': 'zh', 'eng': 'en'}.get(c, 'nat')
    for l in open(p, encoding='utf-8'):
        f = l.rstrip('\n').split('\t')
        if len(f) < 4: 
            if l.strip(): bad.append((c, l[:60]))
            continue
        kind, i, fld, val = f[0].strip(), f[1].strip(), f[2].strip(), f[3].strip()
        if kind == 'food':
            if X and i in X['items'] and val: X['items'][i] = val; tot[1] += 1
            else: bad.append((c, i, fld))
            continue
        x = B.get(i)
        if not x or not val: bad.append((c, i, fld)); continue
        if own != 'nat':
            if fld in ('gloss', 'def', 'ex', 'note'): x.setdefault(fld, {})[own] = val
            elif fld == 'reg': x['reg'] = val
            else: bad.append((c, i, fld)); continue
        elif fld in ('def', 'ex'): x.setdefault(fld, {})['nat'] = val
        elif fld in ('gloss', 'note'): X['cards'].setdefault(i, {})[fld] = val
        elif fld == 'reg': x['reg'] = val
        else: bad.append((c, i, fld)); continue
        tot[0] += 1
    json.dump(L, open(lf, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    if X: json.dump(X, open(xf, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('second reading: card fields', tot[0], 'food names', tot[1], 'not applied', len(bad), bad[:12])
