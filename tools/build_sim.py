"""Similarity networks: flavour item to flavour item, and word to word inside each language.

Items:  cosine over the words that all lexicons say of two things: the same words, and words that map to the same flavours.
Words:  how alike the descriptions are: text of gloss and definition (latent semantic analysis over every lexicon),
        the flavours they map to (rolled up the tree) and the foods and compounds they are linked to.
        Antonym pairs are left out: their descriptions are alike, their meaning is not."""
import json, glob, os, re, collections, sys
import numpy as np, scipy.sparse as sp
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import TruncatedSVD
from sklearn.preprocessing import normalize
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(R, 'site', 'data')
A = json.load(open(os.path.join(D, 'anchors.json'), encoding='utf-8'))
norm = lambda s: re.sub(r'\s+', ' ', re.sub(r'\(.*?\)|[^a-z0-9α-ω, \-]', ' ', s.lower().replace('_', ' '))).strip()
def sing(s):
    w = s.split(' '); x = w[-1]
    x = x[:-3] + 'y' if x.endswith('ies') and len(x) > 4 else x[:-2] if re.search(r'(ch|sh|ss|x|to)es$', x) else x[:-1] if x.endswith('s') and not x.endswith(('ss', 'us', 'is')) else x
    return ' '.join(w[:-1] + [x])
items = A['items']; ix = {o['id']: k for k, o in enumerate(items)}
name = collections.defaultdict(list)
for k, o in enumerate(items): name[sing(norm(o['en']))].append(k)
lex = {}
for p in sorted(glob.glob(os.path.join(D, 'lexicon-*.json'))):
    W = json.load(open(p, encoding='utf-8')); lex[p[-8:-5]] = W if isinstance(W, list) else W['words']
allw = [(c, w) for c in lex for w in lex[c]]; nW = len(allw)
# ---- word x item incidence
rows, cols, val = [], [], []
for r, (c, w) in enumerate(allw):
    got = {}
    for a in w.get('items') or []: got[ix[a['id']]] = {'cause': 1.2, 'names': 1, 'said_of': .8}.get(a['rel'], .8)
    for f in w.get('foods') or []:
        for k in name.get(sing(norm(f.get('en') or '')), []): got.setdefault(k, .8)
    for k, v in got.items(): rows.append(r); cols.append(k); val.append(v)
WI = sp.csr_matrix((val, (rows, cols)), shape=(nW, len(items)))
# ---- word features
txt = [' '.join([w['gloss']['en']] * 3 + [w['def']['en']] + (w.get('en_eq') or []) * 2) for _, w in allw]
T = TfidfVectorizer(stop_words='english', sublinear_tf=True, min_df=2, max_df=.12, ngram_range=(1, 2)).fit_transform(txt)
Z = normalize(TruncatedSVD(220, random_state=1).fit_transform(T)); T = normalize(T)
an = {}; up = {o['id']: (o['axis'],) for o in A['subs']}; dom = {o['id']: o['domain'] for o in A['axes']}
rows, cols, val = [], [], []
for r, (c, w) in enumerate(allw):
    got = collections.defaultdict(float)
    for q, a in enumerate(w['anchors']):
        v = {'exact': 1, 'close': .9, 'narrower': .8, 'broader': .7, 'related': .4}.get(a['rel'], .4) * (1 if q == 0 else .8); i = a['id']; got[i] += v
        ax = up[i][0] if i in up else i
        if ax != i: got[ax] += .7 * v
        if ax in dom: got['d' + dom[ax]] += .2 * v
    for i, v in got.items(): rows.append(r); cols.append(an.setdefault(i, len(an))); val.append(v)
AN = normalize(sp.csr_matrix((val, (rows, cols)), shape=(nW, len(an)))); WN = normalize(WI)
# ---- item similarity: two things are alike when, across all languages, the same or like words are said of them
def cosine(M):                      # rows = things, idf on columns
    df = np.asarray((M > 0).sum(0)).ravel(); M = normalize(M @ sp.diags(np.log(M.shape[0] / np.maximum(df, 1)) + .01)); return (M @ M.T).tocsr()
IW = WI.T.tocsr(); cnt = np.asarray((IW > 0).sum(1)).ravel(); Cw = ((IW > 0).astype(int) @ (IW > 0).astype(int).T).tocsr()
direct = cosine(IW).toarray(); prof = cosine((IW @ AN).tocsr()).toarray(); text = normalize(IW @ Z); text = np.clip(text @ text.T, 0, 1)
S = .45 * prof + .3 * text + .25 * np.minimum(1, 1.6 * direct); m = np.minimum(cnt[:, None], cnt[None, :]); S *= m / (m + 1.6)
key = [sing(norm(o['en'])) for o in items]
for g in name.values():             # the same food filed under two subfamilies is not a finding
    for i in g:
        for j in g: S[i, j] = 0
np.fill_diagonal(S, 0); E = {}
for i in range(len(items)):
    for j in np.argsort(-S[i])[:5]:
        if S[i, j] >= .36: E[(min(i, int(j)), max(i, int(j)))] = float(S[i, j])
sib = {o['id']: o['sub'] for o in items}
pairs = [[items[i]['id'], items[j]['id'], round(v, 2), int(Cw[i, j])] for (i, j), v in sorted(E.items(), key=lambda x: -x[1])]
json.dump({'note': 'item to item similarity: [a, b, strength 0 to 1, words said of both], from the words of all lexicons', 'pairs': pairs}, open(os.path.join(D, 'sim-items.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
print('items with words', int((cnt > 0).sum()), 'pairs', len(pairs), 'items in net', len({x for p in pairs for x in p[:2]}), 'cross subfamily', sum(sib[p[0]] != sib[p[1]] for p in pairs))
# ---- word similarity
base = 0
for c in lex:
    W = lex[c]; n = len(W); s = slice(base, base + n); base += n
    tx = .55 * np.clip(Z[s] @ Z[s].T, 0, 1) + .45 * np.minimum(1, 2.2 * (T[s] @ T[s].T).toarray()); anc = (AN[s] @ AN[s].T).toarray(); it = (WN[s] @ WN[s].T).toarray()
    M = .5 * tx + .35 * anc + .15 * it; np.fill_diagonal(M, 0); idx = {w['id']: k for k, w in enumerate(W)}
    decl = {}
    for w in W:
        for q in w.get('rel') or []:
            if q['id'] in idx: a, b = sorted((idx[w['id']], idx[q['id']])); decl[(a, b)] = q['t'] if decl.get((a, b)) != 'ant' else 'ant'
    for (a, b), ty in decl.items():
        if ty == 'ant': M[a, b] = M[b, a] = 0
    out = {}
    for a in range(n):
        for b in np.argsort(-M[a])[:4]:
            if M[a, b] >= .36: out[tuple(sorted((a, int(b))))] = float(M[a, b])
    for k, ty in decl.items():
        if ty != 'ant': out.setdefault(k, float(M[k]))
    P = [[W[a]['id'], W[b]['id'], round(min(1, v), 2)] for (a, b), v in sorted(out.items(), key=lambda x: -x[1])]
    json.dump({'pairs': P}, open(os.path.join(D, f'sim-{c}.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
print({c: len(json.load(open(os.path.join(D, f'sim-{c}.json')))['pairs']) for c in lex})
if '-v' in sys.argv:
    en = {o['id']: o['en'] for o in items}
    for q in ('coffee', 'tofu', 'oyster', 'black tea', 'potato chips', 'beetroot', 'geosmin', 'strawberry', 'soy sauce', 'durian', 'tomato', 'Sichuan pepper', 'smoked bacon', 'lemon'):
        print(q, [(en[b] if en[a] == q else en[a], v, x) for a, b, v, x in pairs if q in (en[a], en[b])][:7])
    for q in ('cmn:土腥', 'cmn:鲜', 'cmn:Q', 'cmn:回甘', 'cmn:酥脆'):
        P = json.load(open(os.path.join(D, 'sim-cmn.json')))['pairs']; print(q, [(b if a == q else a, v) for a, b, v in P if q in (a, b)][:8])
