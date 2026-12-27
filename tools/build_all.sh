#!/bin/bash
# Rebuild every language whose three final files exist (part A, part B, cuisines), then exposure and fonts.
cd "$(dirname "$0")/.." || exit 1
L="cmn"; for f in data/parts/cuisines_*.jsonl; do c=$(basename "$f" .jsonl); c=${c#cuisines_}; [ -f data/parts/${c}_a.jsonl ] && [ -f data/parts/${c}_b.jsonl ] && [ -f data/coverage/${c}_a.json ] && [ -f data/coverage/${c}_b.json ] && L="$L $c"; done
python3 -I tools/build_data.py $L || exit 1
python3 -I tools/bio.py || exit 1
python3 -I tools/layer.py || exit 1
python3 -I tools/build_intro.py || exit 1
python3 -I tools/merge.py || exit 1
for c in $L; do echo "$c $(python3 -I tools/build_exposure.py $c | tail -1)"; done
python3 -I tools/build_sim.py || exit 1
python3 -I tools/build_i18n.py
python3 -I tools/apply_review.py || exit 1
python3 tools/build_about.py >/dev/null; python3 -I tools/export_dataset.py || exit 1   # sources are tidied first, then the tables, then the size on the page
python3 tools/build_about.py || exit 1
python3 -I tools/build_fonts.py >/dev/null && python3 -I tools/build_fonts.py --check
echo "live: $L"
