# LexicalEntry columns (2026-12-18) — semantics, multi-entry reasons, and the v3→word-map integration guide

Companion to the v3 feature datasets and `06_nt_gentilic_demonyms_survey.md`. This file documents (a) what the `LexicalEntry` ids from the morphology DB actually are, (b) why a single written lexeme can map to several of them, and (c) **how to integrate / populate the v3 features into `word_name_map.tsv`** whenever wanted — with two join routes that do not depend on `LexicalEntry` at all.

DB used: the morphology.sqlite of the ABT pipeline (currently at `~/dev/LXX-Rahlfs-1935/27_Translation_HebrewOT_GreekNT_Grok/sources/morphology.sqlite`; resolve `~/` with `expanduser` in Python — no absolute paths inside repo files). When the same DB is later relocated (e.g. `~/dev/biblemate/data/morphology.sqlite`), only that path line changes.

---

## 1. What the ids are

- `morphology` table: 564,594 rows; **`(Book, WordID)` is unique** (WordID *alone* is not — it repeats across testaments, e.g. WordID 72720 exists in Book 4 and in Book 44).
- `LexicalEntry` cell = comma-joined entry ids:
  - OT: `E70113,H3068,` — an `E…` id plus imported Strong-like `H…` id;
  - NT: `G5183,` — a single `G…` Strong-Greek id.
- **An `E…` id is the WordID of the token where that lexical *entry* begins** in the corpus (E70090 ↔ WordID 90 = אָדָם's earliest token, Gen 1:26; E70008 ↔ WordID 8 = וְ, Gen 1:2). So every E-id always joins back to one concrete morphology row: it is a DB-native, stable entry address.
- The `H…` ids are imported Strong-Hebrew numbers and may be redundant or inconsistent between entries; per the project decision, **OT identity uses the E-number; NT uses the G-number** (there is no alternative for NT). The raw cell keeps **both**, so nothing is lost.

## 2. Why one written lexeme can carry several E-ids (the multi-entry census)

One master row is keyed by the **written name** (one Hebrew string), but the DB's lexicon divides that string into several lexical *entries* when the referents or senses differ. 143 of 2,512 OT master rows (3,079 total) map to 2–3 entries; **all 567 NT rows map to exactly one G-id** (the 39 compound-token rows of the corpus — e.g. Ben-Ammi — are all OT, and a word-level column keeps them as-is).

| Pattern at master level | Rows |
|---|---|
| 2 entries | 139 |
| 3 entries | 4 |
| …with a **singleton entry** (a one-occurrence split) | 78 |
| all entries share the same H-id (granularity/position split) | 89 |
| entries differ in H-id (true homographs) | 54 |

**Reasons, with verified examples** (E = the written name; each E-id = where that *entry* starts):

1. **Different words behind one written name** — קַיִן spans **5 entries**: Cain the person (Gen 4, 16×), the Kenite references in Balaam's oracle (Num 24:22) and Judg 4:11, **Kain the city** (Josh 15:57), and קַיִן "lance/spear" (2 Sam 21:16). אָדָם spans **4**: "mankind" (H120, 552×), Adam the person (H121), **Adam the city** beside Zarethan (Josh 3:16). Some of these are not even names.
2. **Different referents of the same name** — חֲנֹוךְ (Enoch): in the **same verse** (Gen 4:17) the son Enoch and the city named after him are two tokens, and the DB gives the city its own entry (`E70303`, 1 occurrence) alongside the person's (`E70301`, 15×) although both carry H2585.
3. **Senses split across testaments/books** — עֵדֶן: the garden (H5731) beside later-place senses (H5730) at 2 Sm / Ps / Jer / Isa locations.
4. **Entry-granularity redundancy** — 89 of the 143 rows have entries that even agree on the same H-id; the split exists in the DB's own entry numbering, not in the language.

This is exactly why the master/v3 column is **`;`-joined for those rows** (`E70301;E70303` = "the written name Enoch spans these entries") — lossless and semantically honest — while the word-map column carries the exact per-occurrence value.

One precision: the master/v3 value is the union of entry ids over the lexeme's **name-tagged corpus occurrences** — the rows the rebuild actually tracks. DB lexicon entries never tagged as a name in the corpus (e.g. קַיִן "lance/spear" in 2 Sm 21:16, which is not a name occurrence) are **not** listed there; §2 above describes the DB-level picture (Cain: 5 DB entries, 3 of them name-tagged), the master column the corpus-level picture.

## 3. Columns added (build record)

- `word_name_map.tsv` (both versions): **last column `LexicalEntry`** = the **raw DB string** for that row (joined via `(Book, WordID)`; e.g. `E70113,H3068,` / `G5183,`). Faithful copy — both E and H/G parts preserved, compound rows keep two ids.
- `name_master.tsv` (both versions) and **all six `v3_additional_features` tables**: **`LexicalEntry` as the first column** = canonical id: OT = the E-part (sorted, `;`-joined when multiple), NT = the G-id. `name_aliases`: per-member value on each row.
- Change is structural (no rendering changes); recorded as fix_no 9 summary rows in `v3_fixes/fixes_log.tsv`.

## 4. How to integrate v3 features into `word_name_map.tsv` when wanted (Q2, detailed answer)

There are **three reliable routes**; routes A and B do not depend on `LexicalEntry` at all.

### Route A — join on `(testament, lexeme)` (the primary route; already exists)

**Executed 2026-12-18:** `word_name_map_master_v3.tsv` (repo root) = the v2 word map + `meaning_EN`, `meaning_TC`, `meaning_confidence`, `category`, `transliteration`, `lexeme_first_reference` (lexeme-level, shared by the lexeme's rows), `alias_group` (only the 18 alias groups). 38,537 rows × 24 columns, 0-miss joins on the lexeme-level features.

`word_name_map.tsv` carries `Lexeme` (+ `Book` → testament: Book 1–39 = OT, 40–66 = NT), and every v3 table is keyed `(testament, lexeme)`. This is how all v3 tables were joined and all seven fixes were propagated — proven at scale (38,537 + 3,079 rows).

Recipe (populate `meaning_EN`/`meaning_TC`/`category` into every word row):

```python
import csv, os
feat = {}
for ln in open("v3_additional_features/name_meanings.tsv", encoding="utf-8"):
    f = ln.rstrip("\n").split("\t")
    # after this change: f[0]=LexicalEntry, f[1]=lexeme, f[2]=testament, ...
    feat[(f[2], f[1])] = (f[6], f[7])   # (testament, lexeme) -> meaning pair
rows = []
for ln in open("rebuild_v2_with_v3_fixes_applied/word_name_map.tsv", encoding="utf-8"):
    f = ln.rstrip("\n").split("\t")
    tes = "OT" if 1 <= int(f[2]) <= 39 else "NT"
    rows.append(f + list(feat.get((tes, f[6]), ("", ""))))
```

Caveats (all already covered by project conventions):

- The `Lexeme` strings in the word map and the master are **identical by construction** — but they must be re-keyed together when a lexeme key changes (the case-4 rule: stripping a stray cantillation mark touched both versions' word maps and masters plus all v3 tables in one pass).
- Do **not** join on normalized/consonantal forms — the stored strings are already the shared key.

### Route B — join on `(Book, WordID)` (token-exact; for per-token pulls from the morphology DB)

`(Book, WordID)` is unique both in the morphology DB and in `word_name_map.tsv`. `name_first_occurrence.tsv` already carries `first_wordid`, so its reference can be validated: first-occurrence row → `(Book, WordID)` → morphology row. Use this route for per-token context (gloss/ABT/morphology) rather than for v3 features, since v3 features are lexeme-level.

### Route C — the new per-row `LexicalEntry` column (cross-database bridge)

Every word row now carries the raw `E…,H…,/G…,` string. Use it to link the repo to outside databases (biblemate and friends); split on `,` for parts; remember the OT E-part is an entry address (single per row), while 39 OT compound rows carry two ids in one cell. This route is **not** needed for the v3 features already in the repo — Route A does that job.

### Which route when

| Goal | Route |
|---|---|
| Populate v3 meanings/categories into word rows | **A** `(testament, lexeme)` |
| Pull per-token morphology context from the DB | **B** `(Book, WordID)` |
| Link to an external database by lexical identity | **C** `LexicalEntry` (E for OT, G for NT) |
| Find a lexeme's first occurrence | `name_first_occurrence.tsv` (`first_wordid` → B) |

## 5. Invariants to keep (future passes)

- TSV discipline: TAB-separated, no embedded quotes/newlines (citation phrases use 『…』), UTF-8, LF, uniform column count per file.
- Lexeme-key changes always re-key: both versions' word maps + masters + all six v3 tables in the same pass.
- The E/G canonicalization rule (OT = E-part; NT = G-part; multi = `;`-joined ascending) must be re-applied wherever `LexicalEntry` is regenerated, so master and v3 values stay consistent.
