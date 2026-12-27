"""usage: python3 -I tools/alts.py <code> "head:alt,alt;head:alt"   adds spellings to data/alt_additions.json"""
import json, sys, os
p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'alt_additions.json'); A = json.load(open(p, encoding='utf-8')); D = A.setdefault(sys.argv[1], {})
for x in sys.argv[2].split(';'):
    k, v = x.split(':', 1); k = k.strip(); D[k] = D.get(k, []) + [y.strip() for y in v.split(',') if y.strip() not in D.get(k, [])]
json.dump(A, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
