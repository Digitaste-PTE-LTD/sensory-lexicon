#!/usr/bin/env python3
"""Subset the web fonts of the Atlas of sensory words from the current data files.

usage:  python3 -I tools/build_fonts.py            (rebuild everything)
        python3 -I tools/build_fonts.py --check    (only report characters the fonts cannot draw)

Rerun it whenever site/data/*.json or the interface strings change.

Reads   tools/fonts_src/   full fonts (see SOURCES below, all SIL Open Font License 1.1)
        site/data/*.json   every character that the data can show
        site/index.html, site/app.js, site/style.css   interface strings
Writes  site/fonts/*.woff2 and site/fonts/fonts.css (the @font-face rules, with the
        unicode-range of the two Zhuque files), plus site/fonts/LICENSES.txt.

Families, as the page names them:
  'NR'  Newsreader 300 and 400, cut at opsz 16 like the files of the Digitaste visual identity; no italics (identity rule).
        Letters it has no glyph for (pinyin third tone, dotted consonants) are composed by the browser from
        its own base letters and combining marks. 'NB' is the same file drawn 13% larger, for small text.
  'ZQ'  Zhuque Fangsong (朱雀仿宋) in two files:
        zq-core   every CJK character found in the data and the interface right now
        zq-rest   the rest of GB 2312 level 1 (the 3755 most common simplified characters);
                  the browser fetches zq-rest only when a page needs one of its characters,
                  so data added after the last build still renders
Needs: fonttools and brotli (pip install fonttools brotli).
"""
import glob
import json
import os
import sys
import unicodedata

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'tools', 'fonts_src')
SITE = os.path.join(ROOT, 'site')
OUT = os.path.join(SITE, 'fonts')

SOURCES = {
    'nr': 'Newsreader[opsz,wght].ttf',                        # github.com/google/fonts ofl/newsreader (the Latin face of the Digitaste identity)
    'zq': 'ZhuqueFangsong-Regular.ttf',                       # github.com/TrionesType/zhuque release v0.212
}


OTHER = [   # npm @fontsource packages, Noto Project Authors, SIL OFL 1.1
    ('noto-arabic', 'noto-naskh-arabic-arabic-400-normal.woff2', [(0x600, 0x6FF), (0x750, 0x77F), (0x8A0, 0x8FF), (0xFB50, 0xFDFF), (0xFE70, 0xFEFF)]),
    ('noto-devanagari', 'noto-serif-devanagari-devanagari-400-normal.woff2', [(0x900, 0x97F), (0xA8E0, 0xA8FF), (0x1CD0, 0x1CFF), (0x200C, 0x200D), (0x25CC, 0x25CC)]),
    ('noto-thai', 'noto-serif-thai-thai-400-normal.woff2', [(0xE00, 0xE7F), (0x25CC, 0x25CC)]),
    ('noto-cyrillic', 'noto-serif-cyrillic-400-normal.woff2', [(0x400, 0x52F)]),
    ('noto-greek', 'noto-serif-greek-400-normal.woff2', [(0x370, 0x3FF)]),
    ('noto-latin-ext', 'noto-serif-latin-ext-400-normal.woff2', [(0x2BE, 0x2BF)]),
    ('noto-korean', 'noto-serif-kr-korean-400-normal.woff2', [(0x1100, 0x11FF), (0x3130, 0x318F), (0xAC00, 0xD7A3)]),
]


def is_cjk(cp):
    """Characters that belong to the Chinese face rather than to the Latin ones."""
    if 0x3130 <= cp <= 0x318F:   # Hangul letters
        return False
    return (0x2E80 <= cp <= 0x9FFF or 0xF900 <= cp <= 0xFAFF or 0xFE30 <= cp <= 0xFE4F
            or 0xFF00 <= cp <= 0xFFEF or 0x20000 <= cp <= 0x323AF)


def gb2312_level1():
    out = set()
    for hi in range(0xB0, 0xD8):
        for lo in range(0xA1, 0xFF):
            try:
                out.add(ord(bytes([hi, lo]).decode('gb2312')))
            except UnicodeDecodeError:
                pass
    return out


def read_chars(paths):
    seen = set()
    for p in paths:
        with open(p, encoding='utf-8') as f:
            seen.update(ord(c) for c in f.read())
    return seen


def data_chars():
    """Every character in the data files: json.load so that escaped characters count too."""
    seen = set()

    def walk(v):
        if isinstance(v, str):
            seen.update(ord(c) for c in v)
        elif isinstance(v, dict):
            for k, x in v.items():
                walk(k)
                walk(x)
        elif isinstance(v, list):
            for x in v:
                walk(x)

    for p in sorted(glob.glob(os.path.join(SITE, 'data', '*.json'))):
        with open(p, encoding='utf-8') as f:
            walk(json.load(f))
    return seen


# Latin side: what romanizations and native names of the planned languages can need.
LATIN_WANTED = (
    set(range(0x20, 0x7F)) | set(range(0xA0, 0x180))            # Basic Latin, Latin-1, Extended-A
    | set(range(0x180, 0x250))                                  # Extended-B: pinyin ǎ ǐ ǒ ǔ ǖ ǘ ǚ ǜ, ș ț
    | set(range(0x1E00, 0x1F00))                                # Extended Additional: Vietnamese, IAST
    | set(range(0x2B0, 0x300)) | set(range(0x300, 0x370))       # modifier letters, combining marks
    | set(range(0x370, 0x400)) | set(range(0x400, 0x460))       # Greek, Cyrillic 
    | set(range(0x2010, 0x2028)) | {0x2030, 0x2032, 0x2033, 0x2039, 0x203A, 0x2044, 0x20AC}
    | {0x2190, 0x2191, 0x2192, 0x2193, 0x2212, 0x2215, 0x00D7, 0x00B1, 0x2122, 0x2026, 0x2022}
)
# Chinese side: punctuation and full-width forms that text in the data may use.
CJK_PUNCT = set(range(0x3000, 0x3020)) | set(range(0xFF01, 0xFF5F)) | {
    0x2014, 0x2018, 0x2019, 0x201C, 0x201D, 0x2026, 0x00B7, 0x2027, 0x2236, 0x300A, 0x300B, 0xFE4F}


def save_subset(font, cps, name, features=None):
    """Subset an open TTFont to the code points it has and write OUT/name.woff2. Returns the kept set."""
    have = set(font.getBestCmap().keys())
    keep = sorted(cps & have)
    opt = subset.Options()
    opt.flavor = 'woff2'
    opt.layout_features = features if features is not None else ['*']
    opt.name_IDs = [0, 1, 2, 3, 4, 5, 6, 13, 14]
    opt.notdef_outline = True
    opt.hinting = False
    opt.desubroutinize = True
    s = subset.Subsetter(opt)
    s.populate(unicodes=keep)
    s.subset(font)
    path = os.path.join(OUT, name + '.woff2')
    font.flavor = 'woff2'
    font.save(path)
    print(f'  {name}.woff2  {len(keep):5d} characters  {os.path.getsize(path) / 1024:7.1f} KB')
    return set(keep)


def ranges(cps):
    """Compact CSS unicode-range for a set of code points."""
    out, cps = [], sorted(cps)
    i = 0
    while i < len(cps):
        j = i
        while j + 1 < len(cps) and cps[j + 1] == cps[j] + 1:
            j += 1
        out.append(f'U+{cps[i]:X}' if i == j else f'U+{cps[i]:X}-{cps[j]:X}')
        i = j + 1
    return ','.join(out)


def main():
    check_only = '--check' in sys.argv
    missing_src = [f for f in SOURCES.values() if not os.path.exists(os.path.join(SRC, f))]
    if missing_src:
        sys.exit('missing source fonts in tools/fonts_src/: ' + ', '.join(missing_src))
    os.makedirs(OUT, exist_ok=True)

    d_chars = data_chars()
    ui_chars = read_chars(os.path.join(SITE, f) for f in ('index.html', 'app.js', 'style.css')
                          if os.path.exists(os.path.join(SITE, f)))
    used = d_chars | ui_chars
    used_cjk = {c for c in used if is_cjk(c)}
    used_other = {c for c in used if not is_cjk(c) and c >= 0x20}
    level1 = gb2312_level1()
    print(f'data and interface: {len(used_cjk)} CJK characters, {len(used_other)} others')

    zq_have = set(TTFont(os.path.join(SRC, SOURCES['zq'])).getBestCmap().keys())
    fr_have = set(TTFont(os.path.join(SRC, SOURCES['nr'])).getBestCmap().keys())
    fr_have |= {c for c in used_other if all(ord(x) in fr_have for x in unicodedata.normalize('NFD', chr(c)))}   # composed from marks
    no_zq = sorted(used_cjk - zq_have)
    ns_have = {c for _, f, span in OTHER for c in TTFont(os.path.join(SRC, f)).getBestCmap() if any(lo <= c <= hi for lo, hi in span)}
    no_latin = sorted(c for c in used_other - fr_have - zq_have - ns_have if c > 0x7F)
    if no_zq:
        print('  CJK characters Zhuque Fangsong lacks (system font fallback):', ''.join(map(chr, no_zq)))
    if no_latin:
        print('  characters none of the three fonts has (system font fallback):', ''.join(map(chr, no_latin)))
    if check_only:
        return

    wanted_latin = LATIN_WANTED | used_other
    css = ['/* generated by tools/build_fonts.py, do not edit by hand */']

    def face(family, file, weight, style, urange=None):
        css.append("@font-face{font-family:'%s';src:url(%s.woff2) format('woff2');font-weight:%d;font-style:%s;"
                   "font-display:swap%s}" % (family, file, weight, style, ';unicode-range:' + urange if urange else ''))

    print('Newsreader')
    # capitals sit exactly in the middle of the line box, so text in buttons needs no extra padding
    METR = ';ascent-override:83.5%;descent-override:16.5%;line-gap-override:0%'
    for wght in (300, 400):
        inst = instantiateVariableFont(TTFont(os.path.join(SRC, SOURCES['nr'])), {'wght': wght, 'opsz': 16})
        save_subset(inst, wanted_latin, f'newsreader-{wght}')
        for fam, extra in (('NR', ''), ('NB', ';size-adjust:113%')):
            face(fam, f'newsreader-{wght}', wght, 'normal')
            css[-1] = css[-1][:-1] + METR + extra + '}'

    print('Zhuque Fangsong')
    core = (used_cjk | CJK_PUNCT) & zq_have
    rest = (level1 - core) & zq_have
    kept_core = save_subset(TTFont(os.path.join(SRC, SOURCES['zq'])), core, 'zq-core')
    kept_rest = save_subset(TTFont(os.path.join(SRC, SOURCES['zq'])), rest, 'zq-rest')
    face('ZQ', 'zq-core', 400, 'normal', ranges(kept_core))
    face('ZQ', 'zq-rest', 400, 'normal', ranges(kept_rest))
    # 'ZQP': the same file again, limited to the punctuation that Latin fonts also have, so that the
    # Chinese interface can put it ahead of them and draw quotes, dashes and ellipses the Chinese way
    face('ZQP', 'zq-core', 400, 'normal', ranges(kept_core & {0xB7, 0x2014, 0x2018, 0x2019, 0x201C, 0x201D, 0x2026}))

    # 'NS': the Noto serif faces for the scripts Newsreader does not draw. The browser fetches a file only when
    # its script is on the page. Korean is cut to the syllables in use, the others ship whole.
    print('Noto serif, other scripts')
    for name, f, span in OTHER:
        font = TTFont(os.path.join(SRC, f))
        have = {c for c in font.getBestCmap() if any(lo <= c <= hi for lo, hi in span)}
        hit = have & used
        if not hit:
            print(f'  {name}: not used yet')
            continue
        kept = save_subset(font, hit | {c for c in have if c < 0x3200} if name == 'noto-korean' else have, name)
        face('NS', name, 400, 'normal', ranges(kept))

    with open(os.path.join(OUT, 'fonts.css'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(css) + '\n')
    with open(os.path.join(OUT, 'LICENSES.txt'), 'w', encoding='utf-8') as f:
        f.write('The fonts in this folder are subsets of fonts published under the SIL Open Font License 1.1.\n\n'
                'Newsreader: Copyright 2020 The Newsreader Project Authors (http://github.com/productiontype/Newsreader)\n'
                'Zhuque Fangsong (technical preview) v0.212: Copyright 2023 JadeFoci (https://github.com/TrionesType/zhuque)\n'
                'Noto Naskh Arabic, Noto Serif, Noto Serif Devanagari, Noto Serif KR, Noto Serif Thai: Copyright The Noto Project Authors (https://github.com/notofonts)\n\n')
        p = os.path.join(SRC, 'Newsreader-OFL.txt')   # the licence text itself is the same for all
        if os.path.exists(p):
            text = open(p, encoding='utf-8').read()
            f.write(text[text.find('SIL OPEN FONT LICENSE'):] if 'SIL OPEN FONT LICENSE' in text else text)
    print('wrote site/fonts/fonts.css')


if __name__ == '__main__':
    main()
