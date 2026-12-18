# Notice to the translation agent — v3 name-data fixes (2026-12-18)

**Repository: `~/dev/bible-names`** (all file references below are relative to this root; expand `~/` to the user's home directory).

You are (or were) working from **three v2 files delivered before 2026-12-18**: `name_master.tsv`, `word_name_map.tsv`, and `name_overrides_by_verse.tsv`. On 2026-12-18 the names team validated and applied a set of **v3 corrections** on top of that data. Every change is recorded cell-by-cell (before → after, with provenance) in [`v3_fixes/fixes_log.tsv`](v3_fixes/fixes_log.tsv); the human-readable narrative is [`v3_fixes/README.md`](v3_fixes/README.md), and the deep evidence per case is [`05_abt_en_lexeme_mismatch_followup.md`](05_abt_en_lexeme_mismatch_followup.md) and [`06_nt_gentilic_demonyms_survey.md`](06_nt_gentilic_demonyms_survey.md).

Read this file fully before continuing to translate, and run the re-check in §A over text you have already produced.

---

## 0. Which files are authoritative now

Use the updated originals, in this order:

1. `rebuild_v2_with_v3_fixes_applied/word_name_map.tsv` — word-level tags (38,537 rows)
2. `rebuild_v2_with_v3_fixes_applied/name_master.tsv` — lexeme-level defaults (3,079 rows)
3. `rebuild_v2_with_v3_fixes_applied/name_overrides_by_verse.tsv` — per-verse exceptions (1,423 rows on v2 after today's additions/removals; see §1)

Do **not** patch the three files you already have; the fixes were applied in place across linked columns (`EN_variants`, `exception` notes, evidence strings, v3 tables). If you keep your old copies for diffing, treat them as historical only.

**If you re-fetch the files, note the column changes** (also see [`07_lexical_entry_columns.md`](07_lexical_entry_columns.md)):

- `word_name_map.tsv` gained a **last (18th) column**, raw `LexicalEntry` (e.g. `E70113,H3068,` OT / `G5183,` NT).
- `name_master.tsv` gained a **first column** `LexicalEntry` — every former master column has shifted by **+1**. If you parse the master by column index, update your indexes.
- `name_overrides_by_verse.tsv` shape is unchanged (9 columns).
- New optional file: `word_name_map_master_v3.tsv` (repo root) = word map + meanings/categories/transliteration/first-reference/alias_group already populated per word row (38,537 × 24).

## 1. What changed today (case 1–7 summary)

| # | Lexeme | In your old files | Corrected v3 value | Where |
|---|---|---|---|---|
| 1 | `אָבֵל הַשִּׁטִּים` (1 occurrence) | `Moab / 摩押`, anchor BL815 | **`Abel-shittim / 亞伯‧什亭`**, anchor BL10 | Numbers 33:49 |
| 2 | `רוּמָה` (master default) | `Dumah / 度瑪` | **`Rumah / 魯瑪`**; **new override** at Josh 15:52 → `Dumah / 度瑪` | 2 Kgs 23:36 = Rumah; Josh 15:52 = Dumah (DB lemma ר/ד slip) |
| 3 | `בְּדָן` (master default) | `Barak` | **`Bedan / 比但`**; override **moved**: removed at 1 Chr 7:17 (was already correct there), **added** at 1 Sam 12:11 → `Barak` (LXX Βαρακ; TC stays 比但) | 1 Chr 7:17 = Bedan; 1 Sam 12:11 = Barak (EN), 比但 (TC) |
| 4 | `ושׁני` (1 Chr 6:28) | `Gershom / 約珥` (derivation artifact) | **`Vashni / 瓦示尼`**; word-row Confidence B → C; anchor BP1647 kept; the verse prints no יוֹאֵל in the base text | 1 Chr 6:28 |
| 5 | `Τύριος` (Acts 12:20) | `people / 推羅` (BSB phrase head leaked in) | **`Tyrian / 推羅`** (TC unchanged, city-form pair) | Acts 12:20 |
| 6 | `Ναζωραῖος` (13 verses) | `Nazareth / 拿撒勒` | **default `Nazarene / 拿撒勒`** (the lexeme is the demonym); **11 of 13 verses carry overrides → still `Nazareth`** (BSB phrase-token verses); sibling `Ναζαρηνός` kind place → gentilic, rendering unchanged | see §A |
| 7 | demonym cohort (see §A) | place-name ENs (`Cyrene`, `Macedonia`, `Cyprus`, `Nineveh`, `Antioch`, `Jerusalem`) | **demonym ENs**: `Cyrenian`, `Macedonian`, `Cypriot`, `Ninevite` (尼尼微人-class lexeme; keys `Νινενυΐτης`/`Νινενυΐτης` variants), `Antiochene`, `Jerusalemite`; **per-verse overrides keep the BSB phrase forms** at 13 verses; **2 stray word-row ENs fixed**: Acts 21:16 `Kuprios` → `Cyprus`, Luke 11:30 `Nineuites` → `Nineveh` | see §A |

Two judgment items were **deliberately not changed** and need no action: `Ἀσιανός` stays `Asia` (Acts 20:4), `Ἀδραμυττηνός` stays `Adramyttium` (Acts 27:2) — decision notes recorded in the master's `exception` column.

Also today (hygiene, no rendering impact): embedded `"` characters in a few citation cells replaced with 『…』; a `language` column value `greek` filled on 5 NT master rows; trailing-tab rows trimmed.

## 2. The convention behind fixes 5–7 (apply it to untranslated text)

For the NT gentilic class, the data keeps **two layers** and does not force one global rule:

- **Master default = the lexeme-faithful demonym** in English (`Tyrian`, `Nazarene`, `Cyrenian`, …) — this is what untagged future verses of that lexeme would receive.
- **Per-verse overrides carry the BSB phrase-token form** (`Nazareth`, `Cyrene`, `people`, …) exactly where the BSB verse text words it that way — so the *tag layer* mirrors the printed verse, while the *lexeme layer* preserves the grammatical identity (demonym).
- **TC uses the paired 和合本/和修 tag cell** (e.g. 推羅 for both Τύριος and Τύρος; 拿撒勒 for Ναζωραῖος). TC was **not** changed by fixes 5–7.
- 人-form lexemes where the paired cell itself is the people-word (Ἰουδαῖος → `Jews/猶太人`, Ῥωμαῖος → `Romans/羅馬人`, …) are untouched.

When you translate a verse in the lists below, the **verse wording should follow the printed base text** (BSB "people of Tyre", "a boy of Cyrene", …) — the tag columns are data layers, not instructions to rewrite the verse.

### §2.1 Render by context: these Greek words are adjectives — do not copy the tag form into the verse

Most of the NT lexemes in fixes 5–7 are **adjectival gentilics** (Τύριος, Κυρηναῖος, Ναζαρηνός, Μακεδών, Κύπριος, …) that Greek uses flexibly — as an adjective modifying a noun, or **substantivized** ("the Cyrenian" = the Cyrenian *man*; "the Cyrenians" in the synagogue of the Cyrenians, Acts 6:9). The EN and TC tag cells are **identity anchors chosen by the dataset convention, not ready-made verse wording**. The verse data itself shows the gap:

- **Luke 23:26** — tag cells `Cyrene / 古利奈`; the printed 和合本 clause reads **古利奈人西門** (with 人), and traditional English renders it "Simon of Cyrene" / "Simon a Cyrenian" by clause, never by pasting the label.
- **Matthew 2:23** — tag cells `Nazarene / 拿撒勒`; the printed 和合本 reads 稱為**拿撒勒人** (with 人), BSB prints "Nazarene".
- **Acts 6:9** — tag `Cyrenians / 古利奈` (plural substantive in BSB).
- The dataset stores the bare place/adj TC forms (`古利奈`, `拿撒勒`, `塞浦路斯`) deliberately (fixes 5 and 7 changed TC nowhere) — but the printed 和合本/和修 verses add 人 exactly where the clause names a person.

So for untranslated text, judge the clause and render accordingly:

- **English**: render what the sentence needs — "Simon of Cyrene", "a man/woman from X", "the X" (natural substantive English); use the true adjective form only when the Greek adjective actually modifies a noun. Do not paste `Cyrenian`, `Macedonian` … into prose where English would never say it.
- **Traditional Chinese**: follow the 和合本/和修 clause practice — **with 人 when the clause names a person** (拿撒勒人, 古利奈人) and the bare city form when it refers to the place or a phrase head; the tag cell's bare form is an anchor, not a template.
- The master's `category` column (`gentilic` after these fixes) and the word row's `EnglishName`/`ChineseName` give you the identity and the per-verse BSB phrase form already; the connective grammar (of/from/人 suffix/plural marking) is your rendering decision, per context.

## §A. Re-check list for what you have already translated

Scan your produced translation at each of these references for the old renderings named in §1.

**OT**
1. **Numbers 33:49** — was `Moab/摩押` → must be **Abel-shittim / 亞伯‧什亭**.
2. **Joshua 15:52** — must be **Dumah / 度瑪** (word row was already correct; only the lexeme default changed — re-check only if you rendered via the master).
3. **2 Kings 23:36** — must be **Rumah / 魯瑪** (was Dumah/度瑪 in your master).
4. **1 Chronicles 7:17** — stays **Bedan / 比但** (no change; the old override row here was redundant).
5. **1 Samuel 12:11** — EN **Barak** (BSB/LXX reading); TC 比但 unchanged.
6. **1 Chronicles 6:28** — was `Gershom/約珥` → must be **Vashni / 瓦示尼**. This fix is also a **verse-reading convention**, not just a tag correction — translate the clause accordingly:
   - **ABT base text** prints only `…the firstborn וַשְׁנִי, and Abijah` — **no יוֹאֵל appears in the verse at all**, so an EN rendering reads *Vashni* as a **personal name** (the KJV tradition): "…his firstborn was Vashni, and Abijah…". Do **not** supply Joel as the firstborn, and do **not** render וַשְׁנִי as the ordinal "the second" — that is the harmonising tradition (NIV/ESV/NRSV via 1 Sam 8:2), which contradicts the printed base text. The name data (Option A: `Vashni`) exists precisely to agree with the printed text.
   - **Traditional Chinese** layer: 和合本/和修 read the clause as 次子 — no name in the printed TC text. The TC rendering **瓦示尼** belongs to the data layer (used where a TC text does name the word); do not force it into the verse rendering in place of the 和合本 reading.
   - The old `Gershom / 約珥` pair in your files mixes the two sides of this same tradition split (`Gershom` was a pure numbering-collision artifact; `約珥` came from the *other* reading of the same clause, via the anchor label that carries both readings) — so if your already-translated text has "Gershom", "Joel", or "the second" at 1 Chr 6:28, that clause needs a re-read.

**NT (fixes 5–7; TC unchanged in all — check the EN/lexeme layer only)**
7. **Acts 12:20** — was `people` → **Tyrian** (verse text keeps "people of Tyre").
8. `Ναζωραῖος` verses — Matt 2:23; Matt 26:71; Luke 18:37; John 18:5; John 18:7; John 19:19; Acts 2:22; Acts 3:6; Acts 4:10; Acts 6:14; Acts 22:8; Acts 24:5; Acts 26:9. Two rows carry no override and read at word level: **Matt 2:23 → `Nazarene`**, **Acts 24:5 → `Nazarenes`** (plural demonym); the other **11 verses keep `Nazareth`** via overrides. `Ναζαρηνός` (Mark 1:24; 10:47; 14:67; 16:6; Luke 4:34; 24:19) is unchanged (`Nazarene`, 拿撒勒人).
9. `Κυρηναῖος` → **Cyrenian** at Acts 6:9; BSB phrase `Cyrene` kept via override at Matt 27:32; Mark 15:21; Luke 23:26; Acts 11:20; 13:1.
10. `Μακεδών` → **Macedonian** lexeme-layer; phrase `Macedonia` kept via override at Acts 16:9; 19:29; 27:2; 2 Cor 9:2; 9:4.
11. `Κύπριος` → **Cypriot** lexeme-layer; phrase `Cyprus` kept via override at Acts 4:36; 11:20; 21:16 (this row's stray `Kuprios` also corrected).
12. `Νινενυΐτης` → **Ninevite** lexeme-layer; phrase `Nineveh` kept via override at Matt 12:41; Luke 11:30 (stray `Nineuites` corrected); Luke 11:32.
13. `Ἀντιοχεύς` → **Antiochene** lexeme-layer; phrase `Antioch` kept via override at Acts 6:5.
14. `Ἱεροσολυμίτης` → **Jerusalemite** lexeme-layer; phrase `Jerusalem` kept via override at Mark 1:5; John 7:25.

If your translation prints the verse text itself (not the tag), the only real re-check risk in 9–14 is where the old **lexeme default** could have leaked into wording — e.g. "a man of Jerusalem" printed as **"a Jerusalemite"** by pasting the tag form §2.1 warns against; "an Antiochene proselyte" at Acts 6:5 is correct as prose if the base text does not word it identically. When in doubt, follow the base verse text and treat the tag layer as metadata — and likewise re-check any clause where a 人-less Chinese rendering or a bare adjective was copied straight from a tag cell where the clause needed 〜人 ("of") phrasing.

## §B. What has *not* changed

- All word rows outside the references in §A are **bit-identical** to what you received (fixes 2–3 moved overrides only; fix 6 changed master kind/defaults plus the 11 override rows; fix 7 word rows except the two stray translit cells).
- The v1 dataset was kept in sync (`rebuild_v1_with_v3_fixes_applied/`) — irrelevant to you unless you diff versions.
- Renderings are our own derived work; do not copy them outward as if quoted from another dataset.

## §C. Going forward — the standing rules

1. Resolve a name as **word row → (if no row) overrides file → master default**, now from the updated files, so the old mistakes (Moab for Abel-shittim, Gershom for Vashni, gloss-fallback ENs like `people`) do not propagate.
2. Treat `provisional` master rows and `split`/`code`/`bsb` status rows as data, not errors — the adjective/demonym class is provisionally tagged by convention, and fixes 5–7 worked within that convention rather than against it.
3. If you meet a rendering you believe is wrong, do **not** improvise silently: report the `(Book, WordID, Lexeme)` triple back to the names team so a case (like cases 1–7) can be validated and applied consistently on both sides.
4. Feature enrichment (meanings in EN + Traditional Chinese, categories, first occurrences, transliterations, aliases) is available per word row in `word_name_map_master_v3.tsv` — e.g. `category` (`divine/theophoric/gentilic/toponym/person/title/other`) and `meaning_EN/meaning_TC` can inform your rendering decisions; they are advisory, and the tag columns remain the normative layer.
