# Atlas of sensory words

How 15 languages describe the taste, texture and aroma of foods. Live site: https://lexicon.digitaste.ai

Version 0.9.5, trial version. Corrections and additions from native speakers are very welcome: open an issue, or write to us at https://www.digitaste.ai/contact/.

![Atlas of sensory words](site/share.png)

## What is inside

| | |
|---|---|
| Languages | Mandarin Chinese, English, Japanese, Korean, Spanish, French, Italian, Hindi, Arabic, Indonesian, Thai, Portuguese, Russian, German, Turkish |
| Words | 9,200 |
| Foods | 6,229 in two layers: 2,831 ingredients arranged by biology and 3,398 dishes arranged by kind, named in all 15 languages |
| Introductions | two or three sentences on each food, compound and other source, in all 15 languages |
| Local presence | for each food and language: common, known but not everyday, or absent where the language is spoken |
| Flavours | 102 dimensions and 201 subgroups, the same keys for every language |
| Sources | 1,142 in the registry, 1,006 published ones cited on word cards |

## Folders

| Folder | Content |
|---|---|
| `dataset/` | flat CSV tables, for people who only want the data |
| `site/` | the website as served: plain HTML, CSS and JavaScript with three.js, no build step |
| `data/` | source files: word cards, food lists, translations, corrections |
| `tools/` | Python scripts that turn `data/` into `site/data/`, the fonts, `dataset/` and `site/download/` |
| `docs/` | card format (`SPEC.md`), tables of the flavour keys, and literature notes (in Chinese) |

### Tables in `dataset/`

| File | One row is | Joins on |
|---|---|---|
| `words.csv` | a word with its definition, example, register and sources | `id` |
| `word_links.csv` | a word linked to a flavour or an item | `word_id`, `target_id` |
| `word_relations.csv` | a synonym, opposite, part or see-also | `word_id`, `other_id` |
| `flavours.csv` | a flavour dimension or subgroup | `id` |
| `foods.csv` | a food, with its layer, group or kind of dish, introduction and local presence | `id` |
| `exposure.csv` | how much one language area meets a flavour | `lang`, `flavour_id` |
| `sources.csv` | a source | `key` |

`confidence` is `high` for a sense found in a reference and `medium` for the editor's judgement. `basis` is `usage only` for the 731 words that have no dictionary or paper behind them. `target_id` can also name one of the 699 aroma sources and compounds, which are not foods and are listed only in `site/data/anchors.json`.

Exposure `level`: 0 almost none, 1 below typical (below the 40th percentile of flavour regions worldwide), 2 typical (40th to 75th), 3 high (75th and above). The cut points are the same for every language. Empty means unknown: 60 of 241 keys have data.

## Download

- Tables only: [atlas-of-sensory-words-0.9.5.zip](https://lexicon.digitaste.ai/download/atlas-of-sensory-words-0.9.5.zip), the tables above without `exposure.csv`, because some of its original sources allow non-commercial use only.
- Everything: choose Code, then Download ZIP on this page, or `git clone https://github.com/Digitaste-PTE-LTD/sensory-lexicon.git`.

## How to credit

Author: Digitaste Pte. Ltd., Singapore.

> Digitaste. Atlas of sensory words. Version 0.9.5. 2026. https://lexicon.digitaste.ai. CC BY-SA 4.0.

On a website, app or product: Data from the Atlas of sensory words by Digitaste, CC BY-SA 4.0, lexicon.digitaste.ai. If you change the data, say what changed and release it under CC BY-SA 4.0. The same text in 15 languages is at https://lexicon.digitaste.ai/about/.

## Other open work by Digitaste

- [Atlas of the edible](https://edible.digitaste.ai/): the animals, plants, fungi and other things people eat
- [The shape of a sense](https://digitasteid.com/): 65 sensory axes with their descriptors, a reference for this atlas

## Run it

```bash
python3 -m http.server 8000 --directory site    # then open http://localhost:8000
```

Rebuild after changing `data/`:

```bash
pip install fonttools brotli numpy
bash tools/build_all.sh
python3 tools/make_web.py                       # out/lexicon-web.zip, the package for the web host
```

Exposure files are built from the layers of the Global sensory atlas (sensorydb.org), which are not copied here. Without them in `data/sensorydb/`, the build keeps the finished `site/data/exposure-*.json`.

The chat asks a language model through `site/ask/ask.php`, which needs PHP and a key in `ask-config.php` above the public folder (see `ask-config.sample.php`); without a key its button stays hidden.

## Limits

- Introductions and local presence have not been checked one by one yet. "Absent" means that the name in that language is a loan or a description.
- Definitions and examples are newly written and not copied from dictionaries.
- "No word" means that no settled word was found. It does not mean that speakers cannot perceive the flavour.
- Most exposure figures are indirect measures, such as supply per person.

## Licence

Data: CC BY-SA 4.0. Code: MIT. Fonts: SIL Open Font License 1.1. Details and exceptions are in [LICENSE-DATA.md](LICENSE-DATA.md) and [LICENSE](LICENSE).
