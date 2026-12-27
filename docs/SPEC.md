# Atlas of sensory words: dataset spec v0.1

Working title: 感官词语图鉴 / Atlas of sensory words. An open multilingual dataset that maps each
language's own sensory vocabulary (taste, chemesthesis, temperature, texture, aroma) onto one shared,
language-neutral set of sensory anchors, plus the cuisines that use those words.
First language: Mandarin Chinese (`cmn`). 20 to 30 languages follow once the format is approved.

## Layers

1. **Anchors** (`data/anchors.json`, fixed, do not edit): 5 domains, 65 axes (`ax00`..`ax64`),
   176 subfamilies (`ax44.s1`), 1988 reference descriptors (`it0000`..). Taken from the Digitaste ID
   descriptor set. Human-readable table: `docs/anchors_table.tsv` (read it before mapping).
2. **Lexicon** (one JSONL file per language part): one dictionary card per native word.
3. **Cuisines** (JSONL): one card per cuisine of that language area, linked to words.
4. **Sources** (JSON): citation registry, referenced from cards by key.

## Word card (one JSON object per line, UTF-8, no trailing commas)

| field | required | meaning |
|---|---|---|
| `id` | yes | `<lang>:<headword>`, e.g. `cmn:鲜`. Homographs: `cmn:面#2` |
| `lang` | yes | ISO 639-3 code, `cmn` |
| `w` | yes | headword in native script (simplified for cmn) |
| `alt` | no | variants: traditional form, other spellings, e.g. `["鮮"]` |
| `rom` | yes | romanization with tone marks (Hanyu Pinyin for cmn), e.g. `xiān` |
| `pos` | yes | `adj` `noun` `verb` `ideophone` `phrase` `term` (term = technical or professional term) |
| `mod` | yes | array, any of `taste` `chem` `temp` `texture` `aroma` `overall` (overall = whole-flavour impression such as 醇厚, 入味) |
| `gloss` | yes | `{"en": short English gloss (max 6 words), "zh": short Chinese gloss (max 12 chars)}` |
| `lit` | no | literal or morpheme-by-morpheme meaning, `{"en","zh"}`, only when it adds something |
| `def` | yes | `{"zh","en"}` one or two sentences each, written in your own words: what the sensation is, how it differs from near neighbours |
| `anchors` | yes | 1 to 4 mappings `{"id": anchor id, "rel": relation}`; first one is the primary anchor. Prefer a subfamily id when one fits, else the axis id |
| `how` | yes | how the language builds this word: `abstract` (a dedicated quality word that names no source: 腥, 脆, 鲜), `source` (names the source and adds a generic smell or taste word: 蒜香, 奶香, 金属味), `compound` (joins two or more quality words: 麻辣, 酥脆, 咸鲜), `borrowed` (loanword or foreign origin: Q, 咖喱味), `ideophone` (sound-symbolic or vivid reduplicated form: 嘎嘣, 甜丝丝, 软绵绵), `phrase` (descriptive phrase or idiom: 入口即化, 肥而不腻), `metaphor` (a word carried over from another sense or domain: 圆润, 厚, 尖酸, 层次) |
| `equiv` | yes | English translatability: `full` (a plain one-word equivalent exists), `partial` (closest English word loses real nuance), `none` (lexical gap, needs a paraphrase) |
| `en_eq` | no | closest English words, e.g. `["umami","savoury"]` |
| `val` | yes | valence in normal use: `+` `-` `0` `±` |
| `reg` | yes | `everyday` `professional` `literary` `colloquial` `internet` `regional` |
| `use` | yes | array of contexts: `general`, `tea`, `baijiu`, `wine`, `coffee`, `cooking`, `cuisine:<cuisine id>` |
| `region` | no | for regional words: where it is used, `{"zh","en"}` |
| `foods` | yes | 2 to 4 typical foods or collocates `[{"zh","en"}]` |
| `ex` | yes | one natural example sentence `{"zh","en"}`, original, not copied |
| `note` | no | `{"zh","en"}` etymology, character structure, history, cultural point, common confusion. Only verifiable facts |
| `rel` | no | lexical relations `[{"t","id"}]`, `t` in `syn` `ant` `scale` (neighbour on an intensity or quality scale) `comp` (this compound contains that word) `cf` (see also). Target ids need not exist yet |
| `src` | yes | array of source keys (see sources) that support the card |
| `conf` | yes | `high` (standard dictionary sense) or `medium` (your own careful judgement on mapping or nuance) |

Anchor relation `rel` follows SKOS mapping relations:
`exact` (same concept), `close` (near equivalent), `broader` (the word covers more than the anchor),
`narrower` (the word is one specific kind inside the anchor), `related` (associated, not the same thing).

Example:

```json
{"id":"cmn:鲜","lang":"cmn","w":"鲜","alt":["鮮"],"rom":"xiān","pos":"adj","mod":["taste"],"gloss":{"en":"umami, savoury-fresh","zh":"鲜味，鲜美"},"lit":{"en":"fish plus sheep","zh":"鱼与羊合成的会意字"},"def":{"zh":"肉汤、海产、菌菇中由谷氨酸和核苷酸带来的可口味道，也指食材新鲜带来的美味。","en":"The savoury deliciousness that glutamate and nucleotides give to broths, seafood and mushrooms; also the good taste of very fresh ingredients."},"anchors":[{"id":"ax04","rel":"broader"},{"id":"ax04.s2","rel":"close"}],"equiv":"partial","en_eq":["umami","savoury"],"val":"+","reg":"everyday","use":["general","cooking"],"foods":[{"zh":"鸡汤","en":"chicken broth"},{"zh":"蛤蜊","en":"clams"},{"zh":"香菇","en":"shiitake"}],"ex":{"zh":"这锅鱼汤一点味精没放，却鲜得很。","en":"There is no MSG in this fish soup, yet it is wonderfully savoury."},"note":{"zh":"鲜兼有“新鲜”和“鲜味”两义，英语要分别用 fresh 和 umami 才能说清。","en":"One word covers both fresh and umami; English needs two words to say it."},"rel":[{"t":"syn","id":"cmn:鲜美"},{"t":"comp","id":"cmn:咸鲜"}],"src":["xhc","gbt10221"],"conf":"high"}
```

## Cuisine card (JSONL)

```json
{"id":"cui:cmn:chuan","lang":"cmn","zh":"川菜","en":"Sichuan cuisine","rom":"Chuāncài","group":{"zh":"八大菜系","en":"Eight great cuisines"},"region":{"zh":"四川、重庆","en":"Sichuan and Chongqing"},"desc":{"zh":"...","en":"..."},"motto":{"zh":"一菜一格，百菜百味","en":"Each dish its own style, a hundred dishes a hundred flavours"},"words":[{"id":"cmn:麻辣","role":"signature"},{"id":"cmn:鱼香","role":"signature"},{"id":"cmn:嫩","role":"common"}],"anchors":[{"id":"ax12","rel":"related"},{"id":"ax10","rel":"related"}],"dishes":[{"zh":"麻婆豆腐","en":"Mapo tofu","words":["cmn:麻辣","cmn:烫","cmn:嫩"]}],"src":["..."],"conf":"high"}
```

`words[].role`: `signature` (defines the cuisine) or `common`. 8 to 16 words per cuisine. 3 to 5 dishes, each with 2 to 4 word ids.

## Sources (JSON object, key to citation)

```json
{"xhc":{"cite":"中国社会科学院语言研究所词典编辑室. 现代汉语词典（第7版）. 商务印书馆, 2016.","url":"","type":"dictionary","licence":"copyrighted, cited as reference only"}}
```

Keys already defined (reuse them): `xhc` 现代汉语词典第7版; `gbt10221` GB/T 10221-2021 感官分析 术语;
`iso5492` ISO 5492:2008 Sensory analysis, vocabulary; `gbt14487` GB/T 14487-2017 茶叶感官审评术语;
`gbt33405` GB/T 33405-2016 白酒感官品评术语; `moe` 教育部重編國語辭典修訂本; `zdic` 汉典 zdic.net;
`cedict` CC-CEDICT; `wiktionary` Wiktionary; `did` Digitaste ID descriptor set.
Add your own keys in your own sources file with a full citation and a URL where one exists.

## Rules for every card

- Write every definition, gloss, note and example yourself. Dictionaries and standards are references to
  check against and cite by key. Never copy their wording.
- Only real, attested words in current use. No invented compounds. If unsure a word exists or what it means, check it by web search or drop it.
- `note` holds only facts you are confident of or have checked. No folk etymology presented as fact.
- No em dashes (—— or —) anywhere. Use commas, colons or full stops.
- English text: sentence case, British or American spelling consistently (use British: savoury, flavour).
- Chinese text: pure simplified Chinese, Chinese punctuation, no English words unless the term has no Chinese form.
- One card per line. Validate with `python3 -I tools/validate.py <your file>` until it reports 0 errors.

---

# Spec v0.2: changes for every language after Mandarin

Flavour is the base. The anchors are **flavour sources and stimuli** (now 6 domains, 81 axes: the original 65 plus
16 that Mandarin added because its words had no place). Languages are mapped onto the base and may extend it.
`docs/anchors_table.tsv` is regenerated and lists the added axes (`[added by cmn]`): use them where they fit.

## Word card changes

- `how` is required (see the table above).
- `def` and `ex` gain a third key `nat`: the text **in the word's own language** (`def.nat` one sentence written as a
  monolingual dictionary of that language would put it; `ex.nat` the example sentence in native script). `zh` and `en`
  stay required everywhere (`ex.en` and `ex.zh` are translations of `ex.nat`). English (`eng`) and Mandarin (`cmn`)
  cards have no `nat`.
- `rom` is required only for non-Latin scripts: Hepburn with macrons for Japanese, RTGS for Thai. Latin-script
  languages leave `rom` out.
- `w` is the headword in the standard orthography of the language; other scripts and spellings go in `alt`.
- `region` (optional, `{"zh","en"}`) is required when a word is limited to one country or variety of the language.
- `equiv` still means translatability into English. English cards set `"equiv": "full"` and omit `en_eq`.
- `gloss.zh` and `def.zh` are for Chinese readers: natural Chinese, and where Mandarin has a matching word, use it.
- New optional `proposed`: the key of an anchor proposal (see below) when no existing anchor fits the word's primary sense.

## Cuisine card changes

- New required `nat`: the cuisine's name in its own language and script. `rom` only for non-Latin scripts.
  `zh` and `en` stay required. Ids: `cui:<lang>:<slug>`.
- Dish names: `{"nat": native name, "zh", "en", "words": [...]}`.

## Anchor proposals: how a language extends the base

When a word's main sense has no fitting anchor, do not force it. Map it to the nearest anchor with rel `related`,
set `"proposed": "<key>"` on the card, and describe the missing anchor in your proposals file
`data/proposals/<lang>_<part>.json`:

```json
{"kokumi-depth": {"domain": "whole", "zh": "...", "en": "...", "desc": {"zh": "...", "en": "..."}, "words": ["jpn:こく", "jpn:深み"], "why": "what the existing anchors miss"}}
```

Propose sparingly: an anchor is worth adding when at least two words of the language need it, or one word that is
central to the food culture.

`use` values the site can label: general, cooking, tea, coffee, wine, beer, sake, baijiu, spirits, oil, chocolate, cheese, ham,
honey, bread, meat, dates, chilli, perfume, and `cuisine:<cuisine id>`. Use only these.

Coverage: `word` needs a settled word (a dictionary or trade headword, or a fixed everyday word). A free pattern that works
for any source (smell of X, X-like) is `source_only`, however easily it is formed.

`how` for words built on a material (the -y, -oso, -eux, -ig kind), so the counts compare across languages:
- `source` if the food or substance is really in the mouthful (buttery, floury, juicy, brothy)
- `metaphor` if it is likened to something else (rubbery, chalky, silky, sandy)
- `abstract` if it names a structure or quality with no material in it (grainy, flaky, tender)
`borrowed` only for a loan speakers still feel as foreign or recent (creamy, spongy, umami). A long-naturalised loan is
classed by what it does: `abstract` for a quality, `source` for a material.
Basic tastes: if the everyday word is transparently built on the food (salty from salt, salado, salé) it is `source`.

## Method: collect from the language, never translate a list

Build your headword list from the language's own evidence: its monolingual dictionaries, its national sensory
vocabulary standard (the local adoption of ISO 5492), its trade tasting vocabularies (wine, tea, coffee, oil, spirits,
whatever that food culture has), published lexicon studies, and everyday food writing. Do not start from the English
or Mandarin lists and translate them. A language that has no word for something simply has no card for it; that gap is data.
