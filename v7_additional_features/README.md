# v3 additional features

Four enrichment tables over the validated rebuild (`rebuild_v2_with_v3_fixes_applied/name_master.tsv`, 3,079 lexemes, unique key `(lexeme, testament)`). Every row key is byte-identical to the master — join with `name_master.tsv` on `testament` + `lexeme`.

## Files

| File | Rows | Columns | Notes |
|---|---|---|---|
| `name_meanings.tsv` | 3,079 | lexeme, testament, kind, ABT_EN, ABT_TC, meaning_EN, meaning_TC, confidence | Etymological/traditional meaning of each name, in English and Traditional Chinese |
| `name_categories.tsv` | 3,079 | lexeme, testament, kind, ABT_EN, ABT_TC, category | divine / theophoric / gentilic / toponym / person / title / other |
| `name_first_occurrence.tsv` | 3,079 | testament, lexeme, ABT_EN, first_book_no, first_book, first_chapter, first_verse, first_reference, first_wordid | First name-tagged occurrence per (testament, lexeme), from `rebuild_v2_with_v3_fixes_applied/word_name_map.tsv` |
| `name_transliterations.tsv` | 3,079 | testament, lexeme, ABT_EN, transliteration, script | Academic consonantal transliteration of the Hebrew/Greek lexeme |
| `name_aliases.tsv` | 18 groups | alias_group, note, testament, lexeme, ABT_EN | Curated alternate-name cross-references (Jacob↔Israel, Peter↔Cephas↔Simon, court-name sets of Dan 1:7, …). One row per (group, member lexeme) |

Every table now also has a **`LexicalEntry` first column**: the lexical-entry id from the morphology DB — canonical `E…` id for OT (`;`-joined, ascending, when the written name spans several entries; 143 OT rows do), single `G…` Strong id for NT. The id semantics, the multi-entry census, and the integration routes into `word_name_map.tsv` are documented in [`../07_lexical_entry_columns.md`](../07_lexical_entry_columns.md); the join key for this directory's tables remains `(testament, lexeme)`.

## Method and caveats

- **Meanings** follow the BDB/HALOT (Hebrew) and BDAG/ISBE/Smith's (Greek) lexicographic tradition; they are written for this project, not copied from a dataset. `confidence`: `semantic` (attested root etymology; 1,757), `traditional` (widely reported folk/traditional etymology; 352), `uncertain` (scholarly dispute, best-supported gloss given; 613), `unknown` (left empty rather than invented; 357 — mostly Egyptian/Babylonian/Persian/Anatolian borrowed names). Coverage: 2,722 / 3,079 (88.4%). Machine-generated first pass: spot-check `uncertain`/`traditional` rows before trusting a rendering in print.
- **Categories** were judged name-by-name (the master's coarse `kind` column has many places and ethnonyms under `person`; where a lexeme is used for both, the dominant referent wins). Counts: person 1,524, toponym 934, theophoric 443, gentilic 89, other 57 (pagan deity names, months, personified tokens), title 24, divine 8 (LORD, Lord, Jah, Almighty, Jealous, Holy, Immanuel, Hosts).
- **First occurrence** is defined as the earliest `(Book, Chapter, Verse, WordID)` word-map row per `(lexeme, testament)`; `Book` is the canonical 1–66 numbering (OT 1–39, NT 40–66).
- **Transliteration**: Hebrew is the consonantal skeleton with academic diacritics (ʾ aleph, ʿ ayin, ḥ, ṭ, ṣ, š/ś); Greek follows the standard Latin equivalents (ai/oi/ou, th/ph/ch/ps, ō/ē, y for upsilon, nasal conventions in γγ/γκ/μπ/ντ). Deterministic, code-generated.
- **Aliases** are a curated knowledge set (18 groups, 39 rows) verified against the master's `(testament, ABT_EN)` renderings; extend by appending rows that follow the same convention.

## Source of the knowledge tables

`name_meanings.tsv` and `name_categories.tsv` were generated as a parallel word-slice effort (8 slices × ~385 lexemes each), merged under a full coverage-and-alignment validation: all 6,158 rows were asserted key-identical to the master before merging. Slice inputs and outputs are retained in `rebuild_v2_with_v3_fixes_applied/meanings_work/` as the audit trail.
