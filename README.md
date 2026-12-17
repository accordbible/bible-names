# Bible Names Dataset

A names database for Bible translators — one of the datasets supporting **Accord Bible Translation (ABT)** (https://github.com/accordbible/ABT). Every rendering in it is original work produced by this project's own word-aligned pipeline: each word-level rendering is derived from the Hebrew/Greek text at its exact word position, traced to recorded evidence, and machine-validated (38k+ word-level decisions). Existing translations serve only as convention references and cross-checks — nothing is copied wholesale: English renderings follow the BSB's spelling conventions; Traditional Chinese is based on 和合本 (Chinese Union Version), adopting 和合本修訂版 (Revised CUV, RCUV2011) readings **only where the revision differs from 和合本** — a small, documented set. Renderings are keyed to Hebrew/Greek lexemes and word-level IDs.

## Background: two earlier attempts, and why this project exists

Before this repo, two attempts were made to prepare a Bible names database for translators to use; both fell short and were set aside:

1. **First attempt — `22_Translation_HebrewOT_GreekNT/translators_notes/names.tsv`** (3,078 rows, English only). Carefully curated with a written decision log (`principles.md`), per-row evidence (`bsb_votes`, `esv_majority`, `status`) and per-verse disambiguation, but English-only (no Chinese column), only ~560 Greek rows, and 287 `provisional` rows whose spellings were never confirmed. Scored 93.8% against an independent word-level ground truth — good, but incomplete as a translator-facing deliverable.

2. **Second attempt — `24_Translation_HebrewOT_GreekNT/translators_notes/names_master.tsv`** (3,598 rows, English + Traditional Chinese). Wider lexical coverage and the added Chinese column — but its lexeme→name derivation was **verse-scoped co-occurrence voting** rather than word alignment: a lexeme's rendering was picked from whatever name tokens happened to appear in its verses, so ubiquitous names like Israel/以色列 swamped rare ones, the exclusions inverted theophoric votes (יהוה → `Israel`!), and doubled-token artifacts propagated verbatim. 272 rows (7.6%, 9,072 occurrences) carried demonstrably wrong names; it scored only 71.1% against the same ground truth.

The audit and the head-to-head comparison that established all this are preserved below in this README (and in `03_names_22_vs_24_comparison.md`).

**This repo therefore reworks the names database from scratch**, word-aligned (each lexeme votes only over its own aligned renderings), fixing both attempts' failures and keeping their strengths (the 22 file's word-level accuracy and disambiguation design; the 24 file's Chinese column and BSB-first English convention). Nothing is reused as-is: every rendering is re-derived and re-verified at word position, with the two predecessors serving as evidence and negative examples. The result is the validated rebuild in [`rebuild/`](rebuild/) and [`rebuild_v2/`](rebuild_v2/), described in the ✅ section below.

---

## Issues Report: `translators_notes/names_master.tsv`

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

| | **Version 1 (`rebuild/`)** — current deliverable | **Version 2 (`rebuild_v2/`)** — optional extension |
|---|---|---|
| Scope | NT adjectives excluded (plan Q2, all 787 A-* NT lexemes out) | + **curated 17 lexemes / 238 rows** of NT name-bearing adjectives (plan Q2 deferred follow-up) |
| `word_name_map.tsv` | 38,299 rows | 38,537 rows (strict superset of v1 — every v1 row unchanged) |
| `name_master.tsv` | 3,062 lexemes | 3,079 lexemes |
| New in v2 | — | e.g. Ἰουδαῖος `Jews/猶太人` (194), Ῥωμαῖος `Romans/羅馬人`, Ναζαρηνός, Ἐφέσιος, Στωϊκός `Stoic/斯多亞`, Ἰτουραΐα/Τραχωνῖτις, προβατικός `Sheep Gate/羊門` (Jn 5:2), Ἀλεξανδρῖνος/Ἀδραμυττηνός (ship names); excluded: qualifiers and language adjectives (θεόπνευστος, Ἑβραΐς…) — full verdict list in `rebuild_v2/v2_nt_adjectives.tsv` |
| Validation | 14/14 PASS (`rebuild/phase7_report.md`) | 14/14 PASS (`rebuild_v2/` validator extended for `A-*` codes; v1 rows verified unchanged) |
| When to choose | default — simplest scope, if NT adjectives (猶太人 etc.) are covered by regular translation, not name-tagging | if you want `Jew(s)`, `Romans`, ` Nazarene`-type NT adjectives tagged as names in downstream tools |

**Per-version files (same names in both `rebuild/` and `rebuild_v2/`):**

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

Pipeline: Phases 0–7 in `rebuild/` (`phase0_cleanup_and_reconcile.py` … `phase7_validate.py`, `phase7_dryrun.py`); reports `rebuild/phase34_report.md`, `rebuild/phase5_report.md`, `rebuild/phase6_report.md`, `rebuild/phase7_report.md`, `rebuild_v2/v2_report.md`; plan & progress log `04_name_master_rebuild_plan.md`.

**Status:** dry-run ingestion verified (throwaway copy of `morphology.sqlite`, 38,299/38,299 loaded, integrity ok, live DB byte-identical). The old `translators_notes/names_master.tsv` and the live morphology DBs have **not** been overwritten — installation still awaits explicit approval.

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

## 6. Recommended fix

The per-verse vote cannot be patched (each exclusion tweak just relocates the garbage). Re-derive `names_master.tsv` **word-aligned**:

1. **Clean the reference file first**: strip doubled tokens, fix `LOR D`/`LORD s land`/`hezekiah hezekiah`, re-verify the ~2,000 rows with empty `bsb`.
2. **Align by word position**, not verse: for each morphology row of a lexeme, take the rendering at that exact word (via the reference file's token offsets / `exlb_id`, or the already-tagged ABT text), and let each lexeme vote only over its *own aligned* renderings — keeping the BSB-first (EN) and the 和合本-with-修訂版-where-different (TC) conventions as now.
3. **Drop the `LORD`/`耶和華` exclusions** (needed only because co-occurrence pooling distorted the vote); restore יְהוָה → `LORD/耶和華` explicitly.
4. **Restrict the NT side to true proper nouns** (`-P` morphology or `nmpr`-equivalent codes), removing the 8 verb rows and reviewing the 167 heuristic rows.
5. Regenerate, then diff against the current master; expected diff ≈ 272+ rows plus any additional word-alignment corrections.

## 7. Files in this directory

| File | Purpose |
|---|---|
| `README.md` | This report |
| `flagged_rows.tsv` | All 272 flagged rows (9,072 occurrences): `categories` (pipe-separated tags A–I), `testament`, `lexeme`, `count`, `current_ABT_EN`, `current_ABT_TC` |
| `diagnose_names_master.py` | Reproducible diagnostic (regenerates `flagged_rows.tsv` and prints category counts) |
| `04_name_master_rebuild_plan.md` | Rebuild plan + phase-by-phase progress log (Phases 0–7, all done) |
| `rebuild/` | **Version-1 rebuild deliverables — start here** (`word_name_map.tsv`, `name_master.tsv`, `name_overrides_by_verse.tsv`, phase scripts & reports; see the top of this README) |
| `rebuild_v2/` | **Version-2** (optional extension): same files + NT name-bearing adjectives (`v2_nt_adjectives.tsv` verdict list, `v2_report.md`); see the top of this README |
