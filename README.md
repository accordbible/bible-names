# Bible Names Dataset

A names database for Bible translators — one of the datasets supporting **Accord Bible Translation (ABT)** (https://github.com/accordbible/ABT). Every rendering in it is original work produced by this project's own word-aligned pipeline: each word-level rendering is derived from the Hebrew/Greek text at its exact word position, traced to recorded evidence, and machine-validated (38k+ word-level decisions). Existing translations serve only as convention references and cross-checks — nothing is copied wholesale: English renderings follow the BSB's spelling conventions; Traditional Chinese is based on 和合本 (Chinese Union Version), adopting 和合本修訂版 (Revised CUV, RCUV2011) readings **only where the revision differs from 和合本** — a small, documented set. Renderings are keyed to Hebrew/Greek lexemes and word-level IDs.

## The result: fixed, validated, and already in use

The dataset in [`rebuild_v1_with_v3_fixes_applied/`](rebuild_v1_with_v3_fixes_applied/) and [`rebuild_v2_with_v3_fixes_applied/`](rebuild_v2_with_v3_fixes_applied/) is finished, translation-ready work — not an open fix list. The issues report and comparison further down this page are historical record, kept to show how this result was reached and why.

Getting there took substantial, deliberate effort, all of it verified rather than assumed:

- **Independent audit** of the two predecessor name tables — 272 demonstrably wrong rows (9,072 occurrences) machine-flagged, reproducibly diagnosed, and pinned to a structural root cause (see below).
- **A full word-aligned rebuild** across a 7-phase pipeline: 38,299 (v1) / 38,537 (v2) word-level name assignments derived from the Hebrew/Greek text at exact word positions, with 38k+ machine-validated decisions and a 201-row exclusion audit trail.
- **Verification before delivery** — 14/14 machine assertions PASS (divine-name locks, forbidden-string checks, reconciliation, per-verse spot audits against 和修/RCUV and BSB conventions), plus a database-ingestion dry-run (38,299/38,299 rows, integrity ok).

And it already does the job it was rebuilt for. The screenshot below shows the dataset tagging scripture text in **Accord Bible Translation (ABT)** — names resolved, disambiguated, and rendered per word:

![Bible names in use in Accord Bible Translation (ABT)](https://github.com/user-attachments/assets/be5ec30f-72c2-43bd-96d9-2cacd5291c1e)

## Background: two earlier attempts, and why this project exists

Before this repo, two attempts were made to prepare a Bible names database for translators to use; both fell short and were set aside:

1. **First attempt — `22_Translation_HebrewOT_GreekNT/translators_notes/names.tsv`** (3,078 rows, English only). Carefully curated with a written decision log (`principles.md`), per-row evidence (`bsb_votes`, `esv_majority`, `status`) and per-verse disambiguation, but English-only (no Chinese column), only ~560 Greek rows, and 287 `provisional` rows whose spellings were never confirmed. Scored 93.8% against an independent word-level ground truth — good, but incomplete as a translator-facing deliverable.

2. **Second attempt — `24_Translation_HebrewOT_GreekNT/translators_notes/names_master.tsv`** (3,598 rows, English + Traditional Chinese). Wider lexical coverage and the added Chinese column — but its lexeme→name derivation was **verse-scoped co-occurrence voting** rather than word alignment: a lexeme's rendering was picked from whatever name tokens happened to appear in its verses, so ubiquitous names like Israel/以色列 swamped rare ones, the exclusions inverted theophoric votes (יהוה → `Israel`!), and doubled-token artifacts propagated verbatim. 272 rows (7.6%, 9,072 occurrences) carried demonstrably wrong names; it scored only 71.1% against the same ground truth.

The audit and the head-to-head comparison that established all this are preserved below in this README (and in `03_names_22_vs_24_comparison.md`).

**This repo therefore reworks the names database from scratch**, word-aligned (each lexeme votes only over its own aligned renderings), fixing both attempts' failures and keeping their strengths (the 22 file's word-level accuracy and disambiguation design; the 24 file's Chinese column and BSB-first English convention). Nothing is reused as-is: every rendering is re-derived and re-verified at word position, with the two predecessors serving as evidence and negative examples. The result is the validated rebuild in [`rebuild_v1_with_v3_fixes_applied/`](rebuild_v1_with_v3_fixes_applied/) and [`rebuild_v2_with_v3_fixes_applied/`](rebuild_v2_with_v3_fixes_applied/), described in the ✅ section below.

---

## 🧩 v3 additional features — meanings, categories, first occurrences, transliterations, aliases (2026-12-18)

On top of the validated rebuild, [`v3_additional_features/`](v3_additional_features/) ships four enrichment tables (plus curated aliases), all keyed byte-exact to `rebuild_v2_with_v3_fixes_applied/name_master.tsv` (`testament` + `lexeme`; see its [README](v3_additional_features/README.md) for column details and method):

| File | Rows | What it gives translators |
|---|---|---|
| `name_meanings.tsv` | 3,079 | Etymology/traditional meaning of every name in **English + Traditional Chinese** (David → beloved → 蒙愛的; Bethel → house of God → 神的殿), graded `semantic` / `traditional` / `uncertain` / `unknown` — 88.4% coverage, with the 357 genuinely opaque borrowed names left empty rather than invented |
| `name_categories.tsv` | 3,079 | Name type: divine (8) / theophoric (443) / gentilic (89) / toponym (934) / person (1,524) / title (24) / other (57) |
| `name_first_occurrence.tsv` | 3,079 | First occurrence of each name per testament, as a canonical reference (`Genesis 2:4`, `Acts 7:22`, …) with WordID |
| `name_transliterations.tsv` | 3,079 | Academic consonantal transliteration of each Hebrew/Greek lexeme |
| `name_aliases.tsv` | 18 groups | Alternate-name cross-references: Jacob↔Israel, Peter↔Simon↔Cephas, Saul↔Paul, Dan 1:7 court names, … |

All of these tables, both `name_master.tsv` versions, and both `word_name_map.tsv` versions now also carry a **`LexicalEntry`** column from the morphology DB (`E…` entry id for OT, `G…` Strong id for NT; multiple E-ids `;`-joined — see [`07_lexical_entry_columns.md`](07_lexical_entry_columns.md) for the id semantics, the multi-entry census, and the three join routes for integrating the features into the word map).

The Route-A join has since been **executed**: [`word_name_map_master_v3.tsv`](word_name_map_master_v3.tsv) at the repo root = the v2 word map (38,537 word rows, all 17 original columns) with the v3 features populated per word row: `meaning_EN`, `meaning_TC`, `meaning_confidence`, `category`, `transliteration`, `lexeme_first_reference` (the lexeme's first-occurrence reference, shared by all of the lexeme's rows), and `alias_group` (filled only for the 18 alias groups). Perfect 0-miss joins on the lexeme-level features; alias values present on 4,380 rows.

**Published**: download `word_name_map_master_v3.tsv` from the GitHub release **[v3.0](https://github.com/accordbible/bible-names/releases/tag/v3.0)** (2026-12-18) — same file as here, published so translation pipelines can pin to a release instead of the working tree.

---

## 🛠️ v4 fixes — ETCBC-fallback spellings, TC fixes, and `‧` (`U+2027`) standard (2026-12-21)

Building on v3, [`v4_fixes/`](v4_fixes/) resolves **30 OT lexemes** where missing names-file/BSB cells left raw ETCBC fallback transliterations (`Batseba` → `Bathsheba`, `Qadesbarnea` → `Kadesh-barnea`, `Tiglatpileser` → `Tiglath-pileser`, `Kisleyw` → `Kislev`, `Beytsemes` → `Beth-shemesh`, `Qiryatyearim` → `Kiriath-jearim`, `Isboset` → `Ish-bosheth`, `Benhinom` → `Ben-hinnom`, etc.), plus **3 `ABT_TC` corrections** (`קָדֵשׁ בַּרְנֵעַ` → **`加低斯‧巴尼亞`** & `kind=place`; `בֶּן הִנֹּם` `亞割` → **`欣嫩子`**; `שֵׁשַׁךְ` `巴比伦` → **`示沙克`**) and enforces **`‧` (`U+2027`)** as the sole interpunct for compound Traditional Chinese names.

- Full narrative & table: [`v4_fixes/README.md`](v4_fixes/README.md)
- Cell-by-cell audit trail (432 edits): [`v4_fixes/fixes_log.tsv`](v4_fixes/fixes_log.tsv)
- Notice to translation agents: [`09_translation_agent_v4_fixes_notice.md`](09_translation_agent_v4_fixes_notice.md)
- Recommended deliverable: **`word_name_map_master_v4.tsv`** (38,537 × 24; also mirrored in `word_name_map_master_v3.tsv`, `rebuild_v2_with_v3_fixes_applied/`, `rebuild_v1_with_v3_fixes_applied/`, and `v3_additional_features/`).

**Published**: download `word_name_map_master_v4.tsv` from the GitHub release **[v4.0](https://github.com/accordbible/bible-names/releases/tag/v4.0)** (2026-12-21) — same file as here, published so translation pipelines can pin to a release instead of the working tree.

---

## 🛠️ v5 fixes — NT raw-Greek fallback spellings & TC corrections (2026-12-21)

Building on v4, [`v5_fixes/`](v5_fixes/) resolves **22 NT lexemes** (`557` cell edits) that carried raw-Greek fallback spellings (`Stephanos` → `Stephen`, `Galilaios` → `Galilean`, `Smurna` → `Smyrna`, `Klemes` → `Clement`, `Mura` → `Myra`, `Bariesous` → `Bar-Jesus`, `Barionas` → `Bar-Jonah`, `Apsinthos` → `Wormwood`, `Rebekka` → `Rebekah`, etc.) plus critical TC fixes (`Βλάστος` `推羅` → **`伯拉士都`**, `ζηλωτής` `西門` → **`奮銳黨`**, `Σαμαρεῖτις` `撒馬利亞女人` → **`撒瑪利亞女人`**, `Ἑλληνιστής` → **`說希臘話的猶太人`**).

- Full narrative & table: [`v5_fixes/README.md`](v5_fixes/README.md)
- Cell-by-cell audit trail (`557` edits): [`v5_fixes/fixes_log.tsv`](v5_fixes/fixes_log.tsv)
- Notice to translation agents: [`10_translation_agent_v5_fixes_notice.md`](10_translation_agent_v5_fixes_notice.md)
- Recommended deliverable: **`word_name_map_master_v5.tsv`** (`38,537 × 24`; also synced to `v4`, `v3`, `rebuild_v2`, `rebuild_v1`, and `v3_additional_features/`).

---

## 🛠️ v6 fixes — 56 OT fused / ETCBC-fallback spellings & 2 TC bugs (2026-12-21)

Building on v5, [`v6_fixes/`](v6_fixes/) resolves **`56` OT lexemes** (`1,484` cell edits): `54` fused/ETCBC-fallback English spellings (`Ben-hadad`, `Obed-edom`, `Beth-horon`, `En-gedi`, `Ezion-geber`, `Kibroth-hattaavah`, `Baal-peor`, `Cushan-rishathaim`, `Potiphera`, `Nergal-sharezer`, `Lo-ruhamah`, `Zaphenath-paneah`, etc.) plus `2` TC bugs (`אַשְׁבֵּעַ` `伯亚实比` → **`伯亞實比`**, `בַּעַל פְּעֹור` `巴力` → **`巴力‧毗珥`**).

- Full summary: [`v6_fixes/README.md`](v6_fixes/README.md)
- Cell-by-cell audit trail (`1,484` edits): [`v6_fixes/fixes_log.tsv`](v6_fixes/fixes_log.tsv)
- Notice to translation agents: [`11_translation_agent_v6_fixes_notice.md`](11_translation_agent_v6_fixes_notice.md)
- Recommended deliverable: **`word_name_map_master_v6.tsv`** (`38,537 × 24`; also synced to `v5`, `v4`, `v3`, `rebuild_v2`, `rebuild_v1`, `v3_additional_features/`, and `27_Translation_HebrewOT_GreekNT_Grok/sources/`).

**Published**: download `word_name_map_master_v6.tsv` from the GitHub release **[v6.0](https://github.com/accordbible/bible-names/releases/tag/v6.0)** (2026-12-21) — same file as here, published so translation pipelines can pin to a release instead of the working tree.

---

## 🛠️ v7 fixes — `Didumos` → `Didymus` & `exlbp`/`exlbl` ID disambiguation (2026-12-25)

Building on v6 (and including the `2026-12-22` [`audit_exlbl_entries/`](audit_exlbl_entries/) pass), [`v7_fixes/`](v7_fixes/) corrects the English spelling of `Δίδυμος` (`G1324`, `BP2851`, `多馬`; John 11:16, 20:24, 21:2) from `Didumos` to **`Didymus`** (`3` rows changed vs. `v6`).

- Full summary: [`v7_fixes/README.md`](v7_fixes/README.md)
- Enrichment tables: [`v7_additional_features/`](v7_additional_features/)
- Recommended deliverable: **`word_name_map_master_v7.tsv`** (`38,537 × 24`; `word_multi_ids=0`, `word_both=0`).

**Published**: download `word_name_map_master_v7.tsv` from the GitHub release **[v7.0](https://github.com/accordbible/bible-names/releases/tag/v7.0)** (2026-12-25) — same file as here, published so translation pipelines can pin to a release instead of the working tree.

---

## Issues Report: `translators_notes/names_master.tsv`

> **Status: RESOLVED (2026-12-17).** Every issue catalogued in this section was subsequently fixed by the word-aligned rebuild in [`rebuild_v1_with_v3_fixes_applied/`](rebuild_v1_with_v3_fixes_applied/) / [`rebuild_v2_with_v3_fixes_applied/`](rebuild_v2_with_v3_fixes_applied/) — the audit's own recommendations were executed in full (see "How the issues were fixed" below). The report is retained verbatim as the record of why the rebuild was necessary, not as outstanding work.

**Scope**: comprehensive audit of `24_Translation_HebrewOT_GreekNT/translators_notes/names_master.tsv` (3,598 rows: 2,516 OT + 1,082 NT lexemes; 47,950 weighted occurrences).

**Verdict**: the file's English spellings faithfully follow the intended BSB-first rule and its Traditional Chinese follows the 和合本-with-修訂版-where-different rule — the *source-version* logic is correct. However, the **lexeme-to-name derivation algorithm is broken** at a structural level, and **272 rows (7.6%) totaling 9,072 occurrences carry demonstrably wrong or accidental names**, plus upstream tokenization artifacts that guarantee more undetected errors.

| | |
|---|---|
| Source data | `24_Translation_HebrewOT_GreekNT/translators_notes/names_master.tsv` |
| Reference data | `24_Translation_HebrewOT_GreekNT/names_references/names_english_chinese_names_latest.tsv` |
| Deriving script | `24_Translation_HebrewOT_GreekNT/work/prepare_datasets.py` |
| Flagged rows (machine-readable) | `24b_names_master_issues/flagged_rows.tsv` (272 rows, 10 columns incl. issue tags) |
| Reproduce | `python3 -I 24b_names_master_issues/diagnose_names_master.py` |
| Date | 2026-12-17 |

---

## ✅ REBUILD COMPLETE — v1 vs v2, and what files to use (2026-12-17)

The issues documented below have been fixed by a full word-aligned rebuild, delivered in **two versions**:

| | **Version 1 (`rebuild_v1_with_v3_fixes_applied/`)** — current deliverable | **Version 2 (`rebuild_v2_with_v3_fixes_applied/`)** — optional extension |
|---|---|---|
| Scope | NT adjectives excluded (plan Q2, all 787 A-* NT lexemes out) | + **curated 17 lexemes / 238 rows** of NT name-bearing adjectives (plan Q2 deferred follow-up) |
| `word_name_map.tsv` | 38,299 rows | 38,537 rows (strict superset of v1 — every v1 row unchanged) |
| `name_master.tsv` | 3,062 lexemes | 3,079 lexemes |
| New in v2 | — | e.g. Ἰουδαῖος `Jews/猶太人` (194), Ῥωμαῖος `Romans/羅馬人`, Ναζαρηνός, Ἐφέσιος, Στωϊκός `Stoic/斯多亞`, Ἰτουραΐα/Τραχωνῖτις, προβατικός `Sheep Gate/羊門` (Jn 5:2), Ἀλεξανδρῖνος/Ἀδραμυττηνός (ship names); excluded: qualifiers and language adjectives (θεόπνευστος, Ἑβραΐς…) — full verdict list in `rebuild_v2_with_v3_fixes_applied/v2_nt_adjectives.tsv` |
| Validation | 14/14 PASS (`rebuild_v1_with_v3_fixes_applied/phase7_report.md`) | 14/14 PASS (`rebuild_v2_with_v3_fixes_applied/` validator extended for `A-*` codes; v1 rows verified unchanged) |
| When to choose | default — simplest scope, if NT adjectives (猶太人 etc.) are covered by regular translation, not name-tagging | if you want `Jew(s)`, `Romans`, ` Nazarene`-type NT adjectives tagged as names in downstream tools |

**Per-version files (same names in both `rebuild_v1_with_v3_fixes_applied/` and `rebuild_v2_with_v3_fixes_applied/`):**

| File | Role |
|---|---|
| `word_name_map.tsv` | **Word-level authority.** 38,299 rows (v1) / 38,537 (v2), keyed `(Book, WordID)` to `morphology.sqlite`; columns WordID … EnglishName, ChineseName, NameType (person/place), exlbpID/exlblID, Confidence (A/B/C), Evidence, Notes. Use this for anything consuming word IDs (morphology DBs, `.bible` files, MyBible/Marvel morphologyLXX regeneration). |
| `name_master.tsv` | **Compact lexeme table** — the replacement for `24_Translation_HebrewOT_GreekNT/translators_notes/names_master.tsv`. Note: column order differs from the old file (`lexeme, testament, kind, count, ABT_EN, ABT_TC, …` vs old `testament, lexeme, count, ABT_EN, ABT_TC`); use a header-driven loader, not positional. |
| `name_overrides_by_verse.tsv` | Per-verse disambiguation overrides (~1,400 rows: Judas/Judah/Jude, Simon/Peter, Baal senses, …) — companion to `name_master.tsv`. |
| `phase6_excluded_rows.tsv` | Audit trail of 201 excluded rows (Baal common-noun senses, cherubim/ephod common nouns, personified lexemes) — do not reinstate. |
| `VERSION` | plain-text v1/v2 marker file. |

v2-only supporting files: `v2_nt_adjectives.tsv` (the include/exclude verdict table with notes), `v2_nt_adjective_packet.tsv` (RCUV evidence per lexeme), `v2_fill_adjectives.py`, `v2_promote_rcuv.py`, `v2_report.md`.

Key guarantees (both versions, machine-verified):
- יְהוָה 6,828 → `LORD`/`上主` (314 Elohim-pointed verse-pair rows → `GOD`); אֲדֹנָי → `Lord/主`; יָהּ → `LORD/上主`; forbidden TC strings (耶和華/上帝/祂/雅威) absent
- **TC convention vs 22-file/和修: 0 diffs**; EN follows BSB-first (677 documented diffs vs the 22 file's Rahlfs transliterations, e.g. `Ethiopian` not `Aithiops`)
- Zero empty EN/TC/NameType; reconciliation exact (`name_master.tsv` counts sum exactly to the word-map rows); all 272 flagged wrong-form pairs below are gone

Pipeline: Phases 0–7 in `rebuild_v1_with_v3_fixes_applied/` (`phase0_cleanup_and_reconcile.py` … `phase7_validate.py`, `phase7_dryrun.py`); reports `rebuild_v1_with_v3_fixes_applied/phase34_report.md`, `rebuild_v1_with_v3_fixes_applied/phase5_report.md`, `rebuild_v1_with_v3_fixes_applied/phase6_report.md`, `rebuild_v1_with_v3_fixes_applied/phase7_report.md`, `rebuild_v2_with_v3_fixes_applied/v2_report.md`; plan & progress log `04_name_master_rebuild_plan.md`.

**Status:** the dataset itself is complete and verified — dry-run ingestion tested (throwaway copy of `morphology.sqlite`, 38,299/38,299 loaded, integrity ok, live DB byte-identical). The deliverables in [`rebuild_v1_with_v3_fixes_applied/`](rebuild_v1_with_v3_fixes_applied/) and [`rebuild_v2_with_v3_fixes_applied/`](rebuild_v2_with_v3_fixes_applied/) are self-contained and ready for use as shipped; the old `translators_notes/names_master.tsv` and the live morphology DBs have simply been left untouched (no consumers depend on them being overwritten — the rebuilt files stand alongside as drop-in replacements).

The remainder of this README documents the original audit (kept for the record; the fix sections are superseded by the rebuild).

---

| Finding | Severity | Rows | Occurrences |
|---|---|---|---|
| A. Tetragrammaton row corrupted: יְהוָה → `Israel/以色列` instead of `LORD/耶和華` | **Critical** | 1 | 6,828 |
| B. TC vote contaminated to 以色列 (incl. A) | Critical | 47 | ~7,507 |
| C. EN vote contaminated to `Israel` (incl. A) | Critical | 48 | ~7,056 |
| D1. NT verbs included as "names" (capital-letter heuristic) | High | 8 | 51 |
| D2. NT lexemes included without proper-noun morphology (need review; most are legitimate) | Medium | 167 | 1,327 |
| E. EN values are doubled tokens (`Ammonites Ammonites`, …) | High | 23 | 196 |
| F. EN value exists nowhere in the reference file (gloss-fallback orphans; EN-only, TC empty) | Medium | 15 | 17 |
| G. אֲדֹנָי → `GOD`, שֹׁועַ (Shoa) → `GOD/巴比倫` — accidental EN wins | High | 2 | 440 |
| H. Empty `ABT_EN` (קֹהֶלֶת, קַנָּא, בַּחַן, קָדוֹשׁ, נֹעַם) | Medium | 5 | 6 |
| I. Empty `ABT_TC` (31 rows, incl. the 15 F rows) | Medium | 31 | 34 |
| **Union of flagged rows** | | **272 (7.6%)** | **9,072** |

Beyond these *demonstrable* errors, the derivation mechanism (Section 3) means any rare lexeme whose verse co-occurrence pool is dominated by a frequent neighbour is silently misnamed (e.g. `Γαλιλαῖος` → `Peter/彼得`). The true error rate is likely substantially above the 272 demonstrated rows.

## 2. What was verified as correct

- **BSB-first English base (the original instruction) was followed correctly.** `clean_abt_name()` in `prepare_datasets.py` implements `bsb → esvuk16 → engulb`; wherever the reference file's `bsb` cell is non-empty (34,811 of 36,898 name occurrences), the derived ABT rendering matches BSB **100%**. The 2,087 rows where BSB is absent fall back to ESVUK — which is why naive agreement statistics mislead (BSB vs ESVUK coincidentally agree at ~99% of tokens).
- **Traditional Chinese: 和合本 base, with 和合本修訂版 (RCUV2011) readings only where the revision differs**: the two versions' name renderings differ only in a small documented set — 1,362/1,370 master TC strings appear in `rcuv2011t` (vs 1,351 in unrevised `cu1995t`), confirming the output is overwhelmingly 和合本 text; implemented in the builder as the `rcuv2011t → cu1995t` cell order.
- **Counts are exact**: every `count` value matches `morphology.sqlite` under the builder's query criteria (`Book<=39 AND MorphologyCode LIKE '%nmpr%'`; NT `-P`/capitalized heuristic). Zero mismatches, zero duplicate `(testament, lexeme)` keys.
- **OT coverage is complete**: every OT `nmpr` lexeme in the DB has a master row, no master OT lexeme is absent from the DB, and their counts match exactly (NT coverage differs only in that 576 capitalized NT lexemes — mostly verbs — were correctly skipped as non-names).

## 3. Root cause — the lexeme→name vote is verse-scoped, not word-aligned

`prepare_datasets.py` (`aggregate_names()`, lines 134–161) does **word-to-word alignment never**. For each lexeme:

1. Collect `bcv_to_bsb[(book, chapter, verse)]` = a Counter of **every** name token rendered anywhere in that verse (from `names_english_chinese_names_latest.tsv`), and `bcv_to_tc` likewise for Chinese.
2. For each occurrence of the lexeme, add **all** tokens of its verse (weighted) into the candidate pool — explicitly excluding `LORD` (EN) and `耶和華` (TC).
3. Take `most_common(1)`; when the pool is empty, fall back to the *first capitalized* morphology `Gloss`.

Consequences:

1. **The lexeme's own rendering never gets to "vote for itself."** Whatever dominates its verses wins.
2. **Frequent ubiquitous names swamp rare ones.** Israel/以色列 co-occurs almost everywhere, so most rare names lose their own spelling unless their verses happen to be name-sparse.
3. **The `LORD`/`耶和華` exclusions invert the theophoric votes.** For יְהוָה (6,828 verses) the EN pool degenerates to the runner-up `Israel` (1,225 votes after excluding LORD); the TC pool likewise picks 以色列 (1,224 votes). אֲדֹנָי (438) EN gets `GOD` (314 votes — the "Lord GOD" composite tokens, which are *not* excluded) while its TC pools exclude 耶和華 and drop to 以色列 (82).
4. **EN and TC vote on structurally different tokenizations** (EN: BSB-first word tokens; TC: 和修本/和合本 per-verse strings), so even "successful" votes can yield mutually inconsistent pairs: אֲדֹנָי (`GOD` / 以色列), בֵּית אָוֶן (`Jericho` / 以色列), אֶפְרָתָה (`Ephrathah` / 以色列), `καταργέω` (`Israelites` / 以色列).
5. **Reference-file artifacts propagate into the master verbatim** (Section 4).

## 4. Upstream issues in `names_english_chinese_names_latest.tsv` that pollute the master

- **290 rows (92 distinct values) contain doubled tokens** in the `ABT` column: `Ammonites Ammonites`, `Ramoth-gilead Ramoth-gilead`, `Jabesh-gilead Jabesh-gilead`, `Moses Moses`, `Israel Israel`, `Judah Judah Judah`, `hezekiah hezekiah` (lowercase!), etc. 23 master rows (196 occurrences, e.g. עַמּוֹן 106 → `Ammonites Ammonites`) inherited these verbatim.
- Stray artifacts: `LOR D`, `LORD s land`, `LORD s` (missing apostrophes).
- These should be cleaned in the reference file **before** re-deriving the master.

## 5. Issue catalogue (details + examples)

### A. Critical — יְהוָה row (1 row / 6,828 occurrences)

```
OT  יְהוָה  6828  Israel  以色列      ← must be:  OT  יְהוָה  6828  LORD  耶和華
```
> *(Superseded by the rebuild: the confirmed rendering is LORD/上主 — 耶和華/上帝 are forbidden strings in the ABT TC column. See the REBUILD COMPLETE section above.)*

No lexeme in the file maps to `LORD`/`耶和華` at all, while the ABT translation has 6,537+ LORD tokens. Anything consuming names_master for the most frequent name in Scripture resolves to the wrong name.

### B/C. 以色列 / `Israel` contamination (47 TC rows / 7,507; 48 EN rows / 7,056)

Every lexeme whose pools lost (or never contained) its own rendering to the "Israel" runner-up. Beyond the critical A row this hits: בֵּית אֵל (72), קִרְיַת יְעָרִים (19), בֵּית חֹורֹון (14), יָהְצָה, בַּעַל פְּעֹור, עָכָן, אֲרַם נַהֲרַיִם, כּוּשַׁן רִשְׁעָתָיִם, לֹא רֻחָמָה, שְׂפָרַד, מַלְאָכִי, and NT Ἐλισσαῖος (Elisha!), Νεεμάν (Naaman!), Σύρος — full list in `flagged_rows.tsv` (tag `B_TC_ISRAEL_CONTAMINATION` / `C_EN_ISRAEL_CONTAMINATION`).

### D1. NT verbs masquerading as names (8 rows / 51 occurrences)

The builder's NT query accepts any capitalized Greek lexeme (`UNICODE(SUBSTR(Lexeme,1,1)) BETWEEN 913 AND 937`) even without `-P` morphology: πράσσω (22), ἀπειθέω (7), περίκειμαι (5), βοηθέω, ῥύομαι, μέμφομαι (2 each), λυτρόω, καταργέω. These rows should not exist. (They were only "surviving" because the verse-pool vote gave them names via `if testament=='NT' and not tc_best and not en_best: continue`.)

### D2. NT capital-heuristic rows needing review (167 rows / 1,327)

NT rows whose lexeme has no `-P` morphology anywhere. Most are legitimate (`Χριστός` 529, `Φαρισαῖος` 98, `Γαλιλαία` 61 …) but their *names* were still produced by the verse vote, sometimes wrongly — e.g. `Γαλιλαῖος` (Galilean) → `Peter/彼得`, `Μαγδαληνή` → `Mary/馬利亞`, `Βαπτιστής` (Baptist) → `John/約翰`. Genuine names here need re-verification word-by-word.

### E. Doubled-token EN values (23 rows / 196)

`Ammonites Ammonites` (עַמּוֹן 106, בֵּית רְחוֹב 2), `Ramoth-gilead Ramoth-gilead` (26), `Jabesh-gilead Jabesh-gilead` (24), `Hittites Hittites` (14), `Huram-abi Huram-abi`, `Sheva Sheva`, `Jaaziel Jaaziel`, … — direct inheritance of upstream doubled tokens.

### F. Gloss-fallback orphans (15 rows / 17)

When the verse pool is empty, the builder takes the first capitalized morphology `Gloss`. These EN spellings occur **nowhere** in the reference file and 15 of the 31 empty-TC rows are exactly these: מַהֵר שָׁלָל חָשׁ בַּז (`Maher-Shalal-Hash-Baz`), לֹא עַמִּי (`Lo-Ammi`), זִפְרוֹן, בַּעַל שָׁלִשָׁה (`Baal Shalishah`), בֵּית עֵקֶד, גּוּר בָּעַל, בַּת רַבִּים, עֵין עֶגְלַיִם, הַרְמוֹן, רֶגֶם מֶלֶךְ, בֵּית הָרָן, חֲצַר אַדָּר + NT `Γαδαρηνός` (`Gadarene`), `Κλήμης` (`Clement`), `Ἰουδαϊκός` (`Jewish`). EN sourced from lexicon gloss but TC empty = inconsistent sourcing; several spellings deviate from the BSB convention (e.g. BSB uses hyphenated `Baal-Shalishah`-style forms? these need verification per BSB/ABT text).

### G. Accidental EN wins via the un-excluded `GOD` token (2 rows / 440)

אֲדֹנָי (438) → `GOD`/以色列; שֹׁועַ Shoa (2) → `GOD`/巴比倫 (Assyrian district, nothing to do with GOD — pure co-occurrence garbage).

### H/I. Empty fields

- `ABT_EN` empty: קֹהֶלֶת (2× — Qoheleth got *no* votes at all despite being a name), קַנָּא, בַּחַן, קָדוֹשׁ, נֹעַם.
- `ABT_TC` empty: 31 rows / 34 occurrences (superset of F's 15; the others are F-like: rare lexemes whose TC pools never fired).

## 6. How the issues were fixed — delivered as the word-aligned rebuild

The per-verse vote could not be patched (each exclusion tweak just relocates the garbage), so the audit's route — re-derive `names_master.tsv` **word-aligned** — was executed in full as the Phase 0–7 pipeline in [`rebuild_v1_with_v3_fixes_applied/`](rebuild_v1_with_v3_fixes_applied/) (and identically in [`rebuild_v2_with_v3_fixes_applied/`](rebuild_v2_with_v3_fixes_applied/)). Each recommendation, as delivered:

1. **Reference file cleaned first** ✅ — Phase 0 (`rebuild_v1_with_v3_fixes_applied/phase0_cleanup_and_reconcile.py`, `reference_cleaned.tsv`): doubled tokens (`Ammonites Ammonites`, …) and stray artifacts (`LOR D`, `LORD s land`, `hezekiah hezekiah`) eliminated; every downstream rendering re-derives from the cleaned file, and the 22 file's unconfirmed `provisional` spellings were not carried over but re-derived and re-verified at word position (with any remaining gaps resolved or excluded with an audit trail — never left empty).
2. **Derivation moved to word position, not verse** ✅ — `word_name_map.tsv` keys every rendering to `(Book, WordID)`, aligned token-by-token against the reference rows' BSB/和修 text; each lexeme now votes only over its *own aligned* renderings — keeping the BSB-first (EN) and 和合本-with-修訂版-where-different (TC) conventions unchanged.
3. **`LORD`/`耶和華` exclusions dropped; the divine names restored** ✅ — the exclusion no longer exists; an asserted divine glossary locks יְהוָה's 6,828 rows → `LORD/上主` (314 Elohim-pointed pair rows → `GOD`), אֲדֹנָי → `Lord/主`, יָהּ → `LORD/上主`, with forbidden TC strings (耶和華/上帝/祂/雅威) absent by assertion.
4. **NT side restricted to true proper nouns** ✅ — `rebuild_v1_with_v3_fixes_applied/`: only lexemes with real proper-noun evidence; all 8 verb rows (D1) removed, the 167 heuristic rows (D2) re-verified word-by-word. `rebuild_v2_with_v3_fixes_applied/` re-adds 17 curated name-bearing adjectives (`Jews/猶太人`, `Romans/羅馬人`, …) with a documented include/exclude verdict table (`v2_nt_adjectives.tsv`), so both scopes are available.
5. **Result confirmed, not merely "expected"** ✅ — final validation: all 272 flagged wrong-form pairs asserted gone, 14/14 machine checks PASS, reconciliation exact (`name_master.tsv` counts sum exactly to the word-map rows), TC convention **0 diffs** vs 和修, EN standardised to BSB spellings (677 documented modernisations, e.g. `Aithiops` → `Ethiopian`). Full detail in the ✅ REBUILD COMPLETE section above.

## 7. Files in this directory

| File | Purpose |
|---|---|
| `README.md` | This report |
| `flagged_rows.tsv` | All 272 flagged rows (9,072 occurrences): `categories` (pipe-separated tags A–I), `testament`, `lexeme`, `count`, `current_ABT_EN`, `current_ABT_TC` |
| `diagnose_names_master.py` | Reproducible diagnostic (regenerates `flagged_rows.tsv` and prints category counts) |
| `04_name_master_rebuild_plan.md` | Rebuild plan + phase-by-phase progress log (Phases 0–7, all done) |
| `rebuild_v1_with_v3_fixes_applied/` | **Version-1 rebuild deliverables — start here** (`word_name_map.tsv`, `name_master.tsv`, `name_overrides_by_verse.tsv`, phase scripts & reports; see the top of this README) |
| `rebuild_v2_with_v3_fixes_applied/` | **Version-2** (optional extension): same files + NT name-bearing adjectives (`v2_nt_adjectives.tsv` verdict list, `v2_report.md`); see the top of this README |

## License

<a href="https://github.com/accordbible/bible-names">Accord Bible Names</a> © 2026 by <a href="https://github.com/accordbible">AccordBible</a> is licensed under <a href="https://creativecommons.org/licenses/by-nc-sa/4.0/">Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International</a><img src="https://mirrors.creativecommons.org/presskit/icons/cc.svg" alt="" style="max-width: 1em;max-height:1em;margin-left: .2em;"><img src="https://mirrors.creativecommons.org/presskit/icons/by.svg" alt="" style="max-width: 1em;max-height:1em;margin-left: .2em;"><img src="https://mirrors.creativecommons.org/presskit/icons/nc.svg" alt="" style="max-width: 1em;max-height:1em;margin-left: .2em;"><img src="https://mirrors.creativecommons.org/presskit/icons/sa.svg" alt="" style="max-width: 1em;max-height:1em;margin-left: .2em;">
