# NT gentilic demonyms — class-wide survey (2026-12-18)

Builds on case 5 (`Τύριος`, phrase-token artifact) and case 6 (`Ναζωραῖος`/`Ναζαρηνός`), which settled the mechanism and produced the template for this survey. Scope: all **45 lexemes of kind `gentilic`** in the NT of `rebuild_v2_with_v3_fixes_applied/name_master.tsv` (44 from the build + `Ναζαρηνός` promoted by case 6), plus **1 new finding**: `Ἱεροσολυμίτης`, which sits with kind `place` and must be re-kindled.

## Artifacts

| File | Content |
|---|---|
| `06_nt_gentilic_facts.tsv` | per-verse facts: all 348 word-rows of the 45 lexemes with morphology, master EN/TC, and (where a reference tag row exists, joined through `verse_key_map.tsv` because the NT also has English-和合本 key shifts) the esvuk16/bsb/engulb tag tokens and cu1995t/rcuv2011t cells, plus a token classification |
| `06_nt_gentilic_verdicts.tsv` | one row per lexeme: master cell values, EN class, ref-tag distribution, TC-人 count, verdict bucket |

## Method and its two evidence layers

- **Layer 1 — direct tag evidence** (110 of 348 rows matched): reference_cleaned rows sharing the word's verse key, matched by bsb/esvuk16/engulb token equality with the word row's EN (score 4), TC-cell equality (3), exlb-id anchor (2). Only rows scoring ≥ 2 count.
- **Layer 2 — master cell itself** for the 238 rows with **no reference tag row**: this is by design, not a bug — the tag file only carries rows from its own label universe (it contains no `Jews` tag rows at all); those common-demonym words were assigned at build from the BSB rendering chain (22-file/curated), so the master EN is the direct record of the BSB-derived reading.
- EN token classification uses a per-lexeme knowledge table (demonym form vs place form); morphology codes (`N-…` noun vs `A-…` adjective) corroborate.

## The class rule (template = case 6)

**EN**: the lexeme default is the **lexeme-faithful demonym** (`Tyrian`, `Nazarene`), even when BSB habitually phrase-forms the word (`of Tyre`, `of Nazareth`); verses whose paired token is BSB's phrase form carry **per-verse override rows**. Verse *text* always keeps BSB's own wording.
**TC**: follows the paired 和合本/和修 tag cell (class-wide bare city form; the CUV 人 suffix is segmented onto a neighbouring token by the tagger — cf. JOHN 18:5 拿撒勒人耶穌).

## Results — 45 lexemes

**Conforming (29)** — master EN already the demonym; no action:
Ἰουδαῖος `Jews/猶太人`, Ἕλλην `Greeks/希臘`, Σαμαρείτης `Samaritans/撒瑪利亞`, Φιλιππήσιος `Philippians/腓立比人`, Γαλάτης+Γαλατικός `Galatian(s)/加拉太`, Κορίνθιος `Corinthians/哥林多`, Κρής `Cretans/克里特`, Μῆδος `Medes/瑪代`, Πάρθος `Parthians/帕提亞`, Ἐλαμίτης `Elamites/以攔`, Ἄραψ `Arabs/阿拉伯`, Χαλδαῖος `Chaldeans/迦勒底`, Σκύθης `Scythian/西古提`, Νικολαΐτης `Nicolaitans/尼哥拉`, Θεσσαλονικεύς `Thessalonians/帖撒羅尼迦`, Ἀλεξανδρεύς `Alexandrians` + Ἀλεξανδρῖνος `Alexandrian`/亞歷山大, Λαοδικεύς `Laodiceans/老底嘉`, Ἀρεοπαγίτης `Areopagite/亞略巴古`, Μαγδαληνή `Magdalene/抹大拉`, Αἰθίοψ `Ethiopian/埃塞俄比亞`, Ἑλληνίς `Greek/希臘`, Σύρος `Syrian/敘利亞`, Συροφοίνισσα `Syrophoenician`, Ἰταλικός `Italian/義大利`, Ἑλληνιστής `Grecian`, Χανααναῖος `Canaanite/迦南`, Ῥωμαῖος `Romans/羅馬人`.

**Fixed / settled (4)** — case 5 (`Τύριος Tyrian/推羅`), pre-v3 (`Σιδώνιος Sidonian/西頓`), case 6 (`Ναζωραῖος`, `Ναζαρηνός` = `Nazarene`).

### FLIP candidates (6) — apply the case-6 pattern (default = demonym + per-verse overrides carrying BSB's phrase token)

| Lexeme | Master EN → proposed | BSB per-verse reality |
|---|---|---|
| `Κυρηναῖος` (6×) | `Cyrene` → **`Cyrenian`** | 5 phrase-forms (`Cyrene`: Matt 27:32, Mk 15:21, Lk 23:26, Acts 2:10, 11:20 — BSB "…of Cyrene"); **Acts 6:9 already prints `Cyrenians`** (demonym) |
| `Μακεδών` (5×) | `Macedonia` → **`Macedonian`** | mixed: Acts 27:2 `Macedonian` and 2 Co 9:4 `Macedonians` are demonym; Acts 16:9, 19:29, 2 Co 9:2 phrase (`Macedonia`) |
| `Κύπριος` (3×) | `Cyprus` → **`Cypriot`** | all 3 phrase-forms (Acts 4:36 "Levite of Cyprus", 11:20, 21:16); note Acts 21:16 row currently carries a stray translit tag `Kuprios` |
| `Νινευΐτης` (3×) | `Nineveh` → **`Ninevite`** | all 3 phrase-forms ("men of Nineveh"); note the Luke 11:30 row currently carries a stray translit tag `Nineuites` |
| `Ἀντιοχεύς` (1×) | `Antioch` → **`Antiochene`** | Acts 6:5 "a proselyte of Antioch" |
| `Ἱεροσολυμίτης` (2×) | `Jerusalem` → **`Jerusalemite`** **+ kind `place` → `gentilic`** | Mk 1:5 ("all the people of Jerusalem" / 和合本 **耶路撒冷的人**)， Lk 23:7; the word is the demonym of the city's people — the current row even self-warns (*"An untrusted pairing suggested Jerusalem. That spelling is not used."*) and is `provisional` |

For all six: TC keeps the paired tag cell (古利奈/馬其頓/塞浦路斯/尼尼微/安提阿/耶路撒冷) per class convention; anchors kept (BL317/BL747/BL316/BL899/BL68/BL636 — town anchors, as Τύριος keeps BL1184); all word rows stay bit-identical via overrides; status per v2 class (`provisional` stays for the 5 currently-provisional lexemes).

### Judgment cases (2) — recommended no-flip, with decisions recorded

- `Ἀσιανός` (Acts 20:4): BSB prints `Asia`, esvuk16 `Asians`. Recommended: **keep `Asia`** — the modern-English `Asian` names a different people group today and would mislead; and the single verse's CUV 亞細亞 is already tagged.
- `Ἀδραμυττηνός` (Acts 27:2): an `A-DSN` adjective modifying **πλοίου** ("a ship from Adramyttium"). The word is nautical-locative; `Adramyttium` reads clearly. Recommended: **keep `Adramyttium`**.

### Translit-EN cohort (4) — deliberate v2 convention, recommended keep

`Γαδαρηνός` `Gadarenos/加大拉`, `Γαλιλαῖος` `Galilaios/加利利人`, `Γεργεσηνός, Γερασηνός` `Gergesenos/格拉森`, `Σαμαρεῖτις` `Samareitis/撒馬利亞女人`. These EN cells carry the **Greek lexeme transliterated** (v2 NT-adjective pathway, `v2adj-rcu` evidence) where no translation tradition prints an English demonym for a disputed reading (Mark 5:1/Luke 8:26 Gerasa-Gadara text issue; the demonym of a woman in John 4). Recommended: **keep** — they are faithful to the lexeme and honest about uncertainty; a flip here would *manufacture* a rendering tradition that does not exist.

## TC side note (for the record)

Tag cells carrying the CUV 人 suffix are rare in this class (only `Φιλιππήσιος/腓立比人` among the ref-tagged rows) — the tagger's word segmentation normally leaves the bare city form and re-attaches 人 elsewhere. 和合本's actual verse readings carry 人 (古利奈人， 耶路撒冷的人…). The class convention (TC = paired tag cell) is therefore a *word-level* convention; it is **not** a claim about 和合本's verse reading, which translators see in full anyway.

## Proposed execution (one cohort case, not six piecemeal)

**Case 7** — FLIP cohort: the six lexemes above in a single pass, each with: master EN flip (kind re-kind for Ἱεροσολυμίτης), per-verse override rows for the phrase-form verses (list above), v3 re-join (meanings re-derived for the demonym, transliterations unchanged, categories stay `gentilic`), fixes_log rows, README + 05/06 documentation. Word rows bit-identical. **Case 7's two judgment lexemes get decision notes but no EN change.**

Nothing in this survey changes data yet; execution awaits your approval.

## Case 7 — ✅ EXECUTED 2026-12-18 (user-approved)

**FLIP cohort applied** (both `rebuild_v1_with_v3_fixes_applied` and `rebuild_v2_with_v3_fixes_applied`; all v3 tables re-joined; `fixes_log.tsv` fix_no 8):

| Lexeme | Master EN | Overrides (final) |
|---|---|---|
| `Κυρηναῖος` | `Cyrene` → **`Cyrenian`** | 6 (Acts 6:9 `Cyrenians` pre-existing kept; 5 new `Cyrene`) |
| `Μακεδών` | `Macedonia` → **`Macedonian`** | 4 (Acts 27:2 row dropped — now default-covered; 2Co 9:4 `Macedonians` kept; 3 new `Macedonia`) |
| `Κύπριος` | `Cyprus` → **`Cypriot`** | 3 (Acts 21:16 row EN `Kuprios` → `Cyprus` in place; 2 new) |
| `Νινενυΐτης` | `Nineveh` → **`Ninevite`** | 3 (Luke 11:30 row EN `Nineuites` → `Nineveh` in place; 2 new) |
| `Ἀντιοχεύς` | `Antioch` → **`Antiochene`** | 1 (Acts 6:5 `Antioch`) |
| `Ἱεροσολυμίτης` | `Jerusalem` → **`Jerusalemite`**, kind `place` → `gentilic` | 2 (Mark 1:5, Luke 23:7 `Jerusalem`); anchor BL636 kept |

- The two **stray translit row tags** were corrected (word rows in both versions, evidence + `prev-token:` provenance): Acts 21:16 `Kuprios` → `Cyprus`, Luke 11:30 `Nineuites` → `Nineveh` — the only word-map rows changed by case 7; all others bit-identical.
- TC cells and anchors unchanged throughout (class convention); statuses per v2 class kept (`provisional` etc.); `esv_majority_22` provenance column untouched.
- v3: ABT_EN mirrored across meanings/categories/first-occurrence/transliterations for all six; `Ἱεροσολυμίτης` kind/category → `gentilic` in meanings + categories; meaning text kept (all six were already demonym-sensed).
- **Judgment items** (no EN change, decision notes appended to both masters' exception notes): `Ἀσιανός` keeps `Asia` (not `Asian` — the modern term names a different people group; esvuk16 prints `Asians`, BSB `Asia`); `Ἀδραμυττηνός` keeps `Adramyttium` (the adjective modifies the ship, Acts 27:2).
- Reconciliation: per-lexeme override counts == `EN_variants` in both versions (validated); final dataset audit uniform-width and quote-free.

With case 7, the demonym-as-city class is **closed**: the class rule (EN = lexeme-faithful demonym + per-verse phrase-token overrides; TC = paired tag cell) is now applied consistently across all 45 NT gentilic lexemes.
