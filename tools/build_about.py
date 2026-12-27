#!/usr/bin/env python3
"""Information page and panel: site/data/about-<code>.json, one file per language, numbers counted from the live data.
Also tidies site/data/sources.json: private working notes and glosses in a second language are kept out of the citations,
and sources of type usage or corpus get `k`, which the page shows as one sentence in the language of the page."""
import json, os, re, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(R, 'site', 'data'); sys.path.insert(0, os.path.join(R, 'tools'))
from about_text import K, T
import info_text as I, guide_text as G
VERSION, DATE = '0.9.4', '2026-12-27'
GITHUB = True    # the page shows how to get everything from GitHub
ZIP = f'atlas-of-sensory-words-{VERSION}.zip'
rd = lambda f: json.load(open(os.path.join(D, f), encoding='utf-8'))
def wr(f, d, **k): json.dump(d, open(os.path.join(D, f), 'w', encoding='utf-8'), ensure_ascii=False, **k)
S = rd('sources.json'); CJK = r'[\u3040-\u30ff\u4e00-\u9fff]'
FIX = {  # a Japanese author on Thai words, shown on Thai cards, so in Latin letters; and three with remarks inside
 'miyamoto2011': 'Miyamoto Marasri. Systematic relations of taste terms in Thai. Osaka Daigaku Sekai Gengo Kenkyu Senta ronshu, 2011, 5: 79-100.',
 'miyamoto2012': 'Miyamoto Marasri. Evaluative words for taste in Thai. Osaka Daigaku Sekai Gengo Kenkyu Senta ronshu, 2012, 7: 55-73.',
 'miyamoto2013': 'Miyamoto Marasri. Metaphor in Thai expressions of taste. Gengo Bunka Kenkyu, 2013, 39: 125-148.',
 'daijisen_weblio': 'デジタル大辞泉. 小学館. Weblio 辞書. 2026年12月24日閲覧.',
 'laj': '国立国語研究所. 日本言語地図解説 各図の説明 1. 大蔵省印刷局, 1966. 第37図から第41図.',
 'kim2018': '金容美. 味覚を表現する形容詞の意味構造と語彙体系. 博士論文, 中央大学大学院文学研究科, 2018.'}
for k, s in S.items():
    if k.startswith('corpus_'): s['k'] = 'corp'; continue
    if k.startswith(('usage', 'compiler')): s['k'] = 'use'; continue
    c = s['cite']
    if k in FIX: s['cite'] = FIX[k]; continue
    if re.search(CJK + '{2}', c):
        c = re.sub(r'\s*\[[^\[\]]*[A-Za-z]{3}[^\[\]]*\]\.?$', '', c)                                   # English gloss after a Japanese title
        c = re.sub(r'\s*\((?:Counts|Consulted|Table|Prints|Old|Alkaline|Tables)[^()]*(?:\([^()]*\)[^()]*)*\)\.?$', '', c)
        c = re.sub(r'(?<=[.。）)]) ?(?:仅|用其|用来)[^。]*[。.]$', '', c)                                  # what we took from it: a working note
        c = re.sub(r'^Li Mengtao, et al\. .*?（([^）]+)）', r'Li Mengtao, et al. \1', c)
    s['cite'] = c.strip()
wr('sources.json', S, indent=1)
A = rd('anchors.json'); foods = sum(1 for i in A['items'] if i.get('bio')); used = set(); tot = med = use = 0; seen = set()
for c in T:
    x = rd(f'lexicon-{c}.json')
    for w in (x if isinstance(x, list) else x['words']):
        tot += 1; med += w['conf'] == 'medium'; used |= set(w['src']); use += all(s.startswith(('usage', 'compiler', 'corpus')) for s in w['src'])
    e = rd(f'exposure-{c}.json')['anchors']; keys = len(e); seen |= {k for k, v in e.items() if (v.get('exp') or {}).get('lv') is not None}
TITLE = {'cmn': '感官词语图鉴', 'eng': 'Atlas of sensory words', 'fra': 'Atlas des mots des sens'}; SEP = {'spa': '.', 'ita': '.', 'ind': '.', 'por': '.', 'deu': '.', 'tur': '.', 'fra': '\u202f', 'rus': '\u00a0'}
for c in T:
    f = lambda n: f'{n:,}'.replace(',', SEP.get(c, ','))
    v = {'w': f(tot), 'f': f(foods), 's': f(len([k for k in used if not S.get(k, {}).get('k')])), 'm': f(med), 'u': f(use), 'a': str(keys), 'b': str(len(seen)), 'v': VERSION, 'd': DATE, 'z': f'{os.path.getsize(os.path.join(R, "site", "download", ZIP)) / 1e6:.1f}'.replace('.', '.' if c in ('cmn', 'eng', 'jpn', 'kor', 'hin', 'tha', 'arb') else ',')}
    v['t'] = TITLE.get(c) or rd(f'i18n-{c}.json')['ui']['title']
    t = {k: re.sub(r'\{(\w)\}', lambda m: v.get(m[1], m[0]), x) for k, x in [*zip(K, T[c]), *zip(I.K, I.T[c]), *zip(G.K, G.T[c])] if k not in ('l1', 'l2', 'l3', 'l4', 'ab', 'ti', 'hC') or x in I.T[c]}
    u = {} if c in ('cmn', 'eng') else rd(f'i18n-{c}.json'); u = {**u.get('ui', {}), **u.get('uix', {})}
    lab = {'cmn': ('总览', '食物', '语言', '空缺'), 'eng': ('Overview', 'Foods', 'Language', 'Gaps'), 'fra': ('Vue d’ensemble', u.get('vWords', 'Aliments'), 'Langue', 'Lacunes')}.get(c) or [u[k] for k in ('vAll', 'vWords', 'vLang', 'vGaps')]
    for k, x in zip(G.K, G.T[c]): t[k] = x.replace('{A}', lab[0]).replace('{F}', lab[1]).replace('{L}', lab[2]).replace('{G}', lab[3])
    t.update(title=v['t'], ti=t['inf'], zip=ZIP, gh=int(GITHUB), v=VERSION)
    wr(f'about-{c}.json', t, separators=(',', ':'))
print(v)
