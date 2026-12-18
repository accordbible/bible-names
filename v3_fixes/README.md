# v3 fixes applied — corrections on top of the v2 rebuild

This directory documents every correction applied **on top of** the validated v2 rebuild (`rebuild_v2_with_v3_fixes_applied/`). Everything listed here is part of **v3**.

- Full narrative + evidence per case: [`05_abt_en_lexeme_mismatch_followup.md`](../05_abt_en_lexeme_mismatch_followup.md) (repo root).
- Machine-readable change record: [`fixes_log.tsv`](fixes_log.tsv) (one row per changed cell record, with before/after values).
- The **authoritative final files** are the originals updated in place — `rebuild_v2_with_v3_fixes_applied/word_name_map.tsv`, `rebuild_v2_with_v3_fixes_applied/name_master.tsv`, `rebuild_v1_with_v3_fixes_applied/word_name_map.tsv`, `rebuild_v1_with_v3_fixes_applied/word_name_map.tsv`'s master (`rebuild_v1_with_v3_fixes_applied/name_master.tsv`), and the five tables in [`v3_additional_features/`](../v3_additional_features/). This directory records what changed, where, and why; it deliberately does not duplicate the multi-MB deliverables.

## Fix status

| # | Case (lexeme → rendering) | Verdict | Status | Date |
|---|---|---|---|---|
| 1 | `אָבֵל הַשִּׁטִּים` → `Abel-shittim / 亞伯‧什亭` (was `Moab/摩押`) | user-confirmed | ✅ applied (v1 + v2 + all v3 tables) | 2026-12-18 |
| 2 | `רוּמָה` — master default → `Rumah/魯瑪` + per-verse override Josh 15:52 → `Dumah/度瑪` (Option A; word rows untouched) | user-approved | ✅ applied (v1 + v2 + all v3 tables) | 2026-12-18 |
| 3 | `בְּדָן` — master default → `Bedan/比但`; override moved to 1 Sam 12:11 → `Barak` (BSB/LXX reading; word rows untouched) | user-approved | ✅ applied (v1 + v2 + all v3 tables) | 2026-12-18 |
| 4 | `ושׁני֜` → `Vashni/瓦示尼` (Option A; stray `֜` stripped from the lexeme key; `Gershom` = verse-key-collision artifact, fully traced) | user-approved | ✅ applied (v1 + v2 + all v3 tables) | 2026-12-18 |
| 5 | `Τύριος` — EN gloss fallback `people` → `Tyrian` (Acts 12:20); TC 推羅 & anchor BL1184 kept; status `provisional` kept per v2 adjective-class convention (census: 40/45 city-form) | user-approved | ✅ applied (v1 + v2 + all v3 tables) | 2026-12-18 |
| 6 | `Ναζωραῖος` — EN phrase-token default `Nazareth` → `Nazarene` (demonym; 12 per-verse overrides carry the phrase/demonym forms); sibling `Ναζαρηνός` kind `place`→`gentilic` | user-approved | ✅ applied (v1 + v2 + all v3 tables; word rows bit-identical) | 2026-12-18 |
| 7 | demonym cohort (per [`06_nt_gentilic_demonyms_survey.md`](../06_nt_gentilic_demonyms_survey.md)): `Κυρηναῖος`→`Cyrenian`, `Μακεδών`→`Macedonian`, `Κύπριος`→`Cypriot`, `Νινενυΐτης`→`Ninevite`, `Ἀντιοχεύς`→`Antiochene`, `Ἱεροσολυμίτης`→`Jerusalemite` + kind→`gentilic`; 2 stray translit ENs corrected (Acts 21:16 `Kuprios`, Luke 11:30 `Nineuites`); 2 judgment items keep EN with decision notes (`Ἀσιανός`=Asia, `Ἀδραμυττηνός`=Adramyttium) | user-approved | ✅ applied (v1 + v2 + all v3 tables) | 2026-12-18 |

## Case 1 — fixed in full (2026-12-18)

**Row**: `rebuild_v2_with_v3_fixes_applied/word_name_map.tsv` WordID 91243, Book 4 (Numbers) 33:49, Word `אָבֵ֣ל הַשִּׁטִּ֑ים`; single-occurrence master row `(OT, אָבֵל הַשִּׁטִּים)`.

**Changes** (recorded cell-by-cell in `fixes_log.tsv`):

1. Word-map + master: `Moab/摩押` → **`Abel-shittim/亞伯‧什亭`**.
2. Word-map + master: `exlblID` `BL815` (Moab) → **`BL10`** (`Abel-Shittim/亞伯‧什亭` — the correct anchor already exists in `index2_label_dicts.tsv`; no reference-tree change needed. Note: index2 label is capital-S `Abel-Shittim`; ABT columns use the user's spelling `Abel-shittim`).
3. Evidence/notes rewritten with full provenance (`prev-token:Moab;prev-exlbl:BL815`), Confidence stays **A**.
4. v3 tables re-joined: meanings → `meadow of acacias / 橡樹草場` (semantic; was Moab's gloss); category → **`toponym`** (was `gentilic`); EN updated in first-occurrence and transliterations tables.

**Not changed**: `BL815` itself stays valid for the true Moab lexemes (`מוֹאָב` etc.) — only this single occurrence was mis-anchored.

## Case 2 — fixed (2026-12-18, Option A)

**Decision**: master default for `רוּמָה` (OT, 2 occurrences) → **`Rumah/魯瑪`** (the lexeme's own certain reading, 2 Kgs 23:36 — mother of King Jehoahaz), **plus a new per-verse override** at Josh 15:52 → `Dumah/度瑪`. Word-map rows untouched (both already correct). Meanings re-derived for the true root: `height; elevation / 高地` (semantic).

**Why**: standard Hebrew editions/lexica (BDB, HALOT) place the Judahite hill-country town at Josh 15:52 under `דּוּמָה` Dumah; the morphology DB's `רוּמָה` lemma there is almost certainly a ר/ד slip — so `Rumah` as a name certainly belongs to 2 Kgs 23:36 only, and the Josh verse is a *Simon/Peter-style* per-verse exception, now carried in `name_overrides_by_verse.tsv` (WordID 122070, evidence `code;token:Dumah;…;manual-fix-2026-12-18;user-confirmed;note:db-lemma-ר/ד-slip-per-05-followup-case2`).

**Auditor's note**: while applying this, a v1/v2 override-file difference surfaced (2 rows for יָהְצָה Josh 13:18/21:36) — verified **intentional**: v2 updated the TC to 和修 雅哈撒 so the word rows and the lexeme default converged and the overrides were absorbed. No defect.

## Case 3 — fixed (2026-12-18)

**Diagnosis first, then a smaller fix than originally thought**: re-verification showed a per-verse override for 1 Chr 7:17 → `Bedan/比但` already existed in both versions (the original audit missed it — grep used book names where the file uses book *numbers*). The word-level output was already correct at both verses. Only the lexeme-level default was left wrong, so:

- `name_master.tsv` (both): default `Barak` → **`Bedan/比但`** (TC unchanged — 和合本 reads 比但 at both verses); the impossible EN/TC pair `Barak//比但` is gone at lexeme level.
- `name_overrides_by_verse.tsv` (both): 1 Chr 7:17 row removed; new row at **1 Sam 12:11 → `Barak`** (WordID 147464, full provenance evidence). Net row count unchanged; per-word output bit-identical.
- v3 tables: meaning re-derived for Bedan — **`uncertain in lexicography; possibly related to Dan (judging) or a form of Abdon` / 意思不明；可能與但（審判）或押頓縮形有關** (uncertain; the old "lightning" was Barak-based).

**Why modern translations print Barak at 1 Sam 12:11** (full rationale in `05_abt_en_lexeme_mismatch_followup.md`): LXX reads Βαρακ (Vorlage ברק); Judges-deliverer chronology (Gideon → **Barak** → Jephthah → Samuel) fits exactly; MT בְּדָן is unattested as a judge — yet MT-kept (KJV/ESV) and 和合本 (比但) readings are legitimate, so the dual convention carries the disagreement per-verse rather than "correcting" either side.

## Case 4 — fixed (2026-12-18, Option A — name reading, per the ABT base text)

**Row**: 1 Chr 6:28, WordID 394196, word `וַשְׁנִ֖י` (gloss *Vashni*, morphology `nmpr`); master row `Gershom/約珥` → **`Vashni/瓦示尼`**; lexeme key `ושׁני֜` → `ושׁני` (stray cantillation mark U+059C stripped) through both versions and all four v3 tables; word row Confidence B → C (curated); index2 anchor BP1647 kept (label `Joel/Vashni 約珥` — the person id both readings agree on). Meaning → `second` / 第二 (semantic).

**Translations discussion** (full version in `05_abt_en_lexeme_mismatch_followup.md`):

| Reading | Tradition |
|---|---|
| **Personal name "Vashni"** — ABT's base text clause is `…the firstborn וַשְׁנִי, and Abijah`, **no יוֹאֵל in the verse at all** | KJV 1611; ABT prints Vashni → **Option A makes the names data agree with the printed translation** |
| **Ordinal "and the second (son)""**, with *Joel supplied as firstborn* (base variant `יוֹאֵל בְּכוֹרוֹ וַשֵׁנִי אֲבִיָּה`, harmonising 1 Sam 8:2) | NIV/NLT/GNT/ESV/NRSV; 和合本/和修 read 次子 (no name at all) so TC uses the documented 和合本-elides class → `瓦示尼` |
| **"Gershom"** | no translation tradition — pure derivation artifact, see below |

**Why Gershom existed (root cause, fully traced)**: the DB is English-numbered, the reference file 和合本-numbered; in the 1 Chr 6 reflow region the two schemes diverge ~15 verses, and at key `13/6/28` the *reference* holds the Levi-genealogy line `Jahath/Gershom/Levi` (English 6:43) while the *DB* holds the Samuel-sons clause. The 22-file pooled `ושני` over the shared key → default `Gershom`; the rebuild's `default-22` chain inherited it; TC `約珥` came from the Joel side of BP1647's both-readings label. Two artifacts, one row — neither had standing in the base text.

**Follow-up leads opened**: (a) sweep the 1 Chr 6 reflow window (ref keys ≈ 6:20–30) for other one-shot lexemes with `default-22`-sourced EN; (b) write an explicit DB-English vs reference-和合本 numbering map into the rebuild docs (same class as the documented Exodus region).

## Case 5 — fixed (2026-12-18, Option A: the v2 NT-gentilic convention)

**Row**: Acts 12:20, WordID 72720, Word `Τυρίοις` (dative plural, morph `a-pdsmn`); the only one of the five cases that was self-flagged `provisional`.

**Mechanism of the error**: the BSB cell reads **"people of Tyre"**; the zip-pairing fed the phrase's head token `people` into `ABT_EN` — a generic *gloss* standing where a *name/adjective* belongs — while TC already had the name 推羅. One word, half of a phrase.

**Decision (per the 45-row NT-gentilic census, 2026-12-18)**: the dataset follows the paired 和合本/和修 cell per word, with no blanket rule —

- **人-form (5 rows)** where the paired cell is itself the people-word: Ἰουδαῖος `Jews/猶太人`, Ῥωμαῖος `Romans/羅馬人`, Γαλιλαῖος `Galilaios/加利利人`, Φιλιππήσιος `Philippians/腓立比人`, Σαμαρεῖτις `Samareitis/撒馬利亞女人`;
- **City-form (40 rows, the dominant class)** — including `Σιδώνιος = Sidonian/西頓` in the very same verse, Κορίνθιος, Λαοδικεύς, Μακεδών, Κύπριος, Σύρος …

so `Τύριος` joins the dominant class: **EN `Tyrian`**, TC **推羅 kept** (city-form, symmetric with Sidonian/西頓). Verse text keeps BSB's "people of Tyre" — tag and verse phrase are different layers (same as Jews/猶太人 tags over BSB verses printing "Judea"). Confidence stays A; no override needed (single occurrence).

**Changes** (each recorded in `fixes_log.tsv`):
1. Word-map (both versions): EN `people` → `Tyrian`; TC/exlblID BL1184/Confidence unchanged; evidence + `manual-fix-2026-12-18;user-confirmed;prev-token:people(bsb-phrase-token)`.
2. Master (both versions): ABT_EN `people` → `Tyrian`; status **`provisional` kept deliberately** — Ῥωμαῖος and Σιδώνιος (both settled) still carry it; it is this class's normal state, not a known-wrong flag; note rewritten to record decision + precedent + census.
3. v3 tables re-joined: meaning → `Tyrian; of Tyre (the rock)`; category `person` → **`gentilic`** (corrected); first-occurrence and transliterations EN updated.

**Follow-up leads opened**: (a) `Ναζωραῖος` → EN "Nazareth" (13×) looks mislabeled — the lexeme is the demonym (Nazarene class), not the place; (b) one-time survey of the wider demonym-rendered-as-city class (Ἱεροσολυμίτης → "Jerusalem", Κυρηναῖος → "Cyrene", Ἀντιοχεύς → "Antioch" …): choose tag-as-gentilic vs tag-as-city for the whole class at once, not piecemeal.

## Case 6 — fixed (2026-12-18, Option A: the demonym as lexeme default — case-5's phrase-token mechanism, inverted)

**Rows**: `Ναζωραῖος` (NT, 13×) and its sibling `Ναζαρηνός` (NT, 6×); `Ναζαρέθ, Ναζαρά` (the town, 12×) untouched.

**Diagnosis**: `ὁ Ναζωραῖος` is the demonym in every occurrence. BSB prints it plainly at only 2 of 13 verses (Mat 2:23 `Nazarene`, Act 24:5 `Nazarenes` — both already had override rows); the other 11 print the phrase form **"Jesus of Nazareth"**, whose token `Nazareth` became the 22-file lexeme default — the same phrase-token artifact as case 5, with the phrase form dominant instead of marginal. The sibling `Ναζαρηνός`'s six tag cells (which carry 拿撒勒人) proved the fix target from within the dataset: a demonym lexeme's default **is** `Nazarene`.

**Changes**:
1. Master (both): `ABT_EN` `Nazareth` → `Nazarene`; **TC 拿撒勒 kept** (paired tag cell, class convention cf. `Sidonian/西頓`/`Tyrian/推羅`); anchor **BL878 kept** (as Τύριος keeps BL1184); status `bsb` kept; exception note rewritten; `EN_variants` 2 → 12.
2. Overrides (both): Mat 2:23 row removed (now equal to the default); **11 rows added** for the phrase verses (Matt 26:71; Luke 18:37; John 18:5/7/19:19; Acts 2:22/3:6/4:10/6:14/22:8/26:9) → `Nazareth/拿撒勒`; Acts 24:5 `Nazarenes` kept. **All 13 word-map rows bit-identical before/after.**
3. `Ναζαρηνός` master (both): kind `place` → `gentilic` (nothing else — its EN/TC were already correct).
4. v3 re-joined: `Ναζωραῖος` meaning → `one from Nazareth; in Matt 2:23 linked by tradition to the netzer (branch) prophecy` / 拿撒勒人；馬太福音2:23傳統上亦連於「枝子」的預言 (semantic); `Ναζαρηνός` category `title` → `gentilic`; ABT_EN mirrored in categories/first-occurrence/transliterations.

**Why TC stays 拿撒勒 while the sibling has 拿撒勒人**: pure tag-segmentation; unifying the pair belongs to the pending class survey (lead below), not to piecemeal fixing.

**Survey insight recorded for the class survey**: the bare-city TC cells across the NT gentilics (古利奈, 安提阿, 塞浦路斯 …) are likewise tag artifacts, not the 和合本 verse readings (which typically carry the 人 suffix). The case-5 "40/45 city-form" census described the *tag* layer; the survey must first build the per-verse facts table (BSB demonym vs "of X" phrase; 和合本 人-suffix placement) before settling the class rule — **case 6 is its template.**

## Case 7 — fixed (2026-12-18, the 06-survey FLIP cohort)

**Basis**: [`06_nt_gentilic_demonyms_survey.md`](../06_nt_gentilic_demonyms_survey.md) (45-lexeme class survey). The case-6 demonym rule applied class-wide to the six FLIP candidates:

- `Κυρηναῖος` `Cyrene`→`Cyrenian` (6 overrides), `Μακεδών` `Macedonia`→`Macedonian` (4; Acts 27:2 dropped as default-covered), `Κύπριος` `Cyprus`→`Cypriot` (3), `Νινενυΐτης` `Nineveh`→`Ninevite` (3), `Ἀντιοχεύς` `Antioch`→`Antiochene` (1), `Ἱεροσολυμίτης` `Jerusalem`→`Jerusalemite` **+ kind `place`→`gentilic`** (2 overrides; its old untrusted-pairing note retired — Jerusalem is the BSB phrase token, not a mistrust of the reading).
- Per-verse overrides carry BSB's phrase tokens (`Cyrene`, `Macedonia`, `Cyprus`, `Nineveh`, `Antioch`, `Jerusalem`); **all word rows bit-identical except the two stray translit corrections** (Acts 21:16 `Kuprios`→`Cyprus`, Luke 11:30 `Nineuites`→`Nineveh`, both versions, full provenance).
- TC cells + anchors unchanged (class convention: TC = paired tag cell; `Ἱεροσολυμίτης` keeps BL636 as the town id, cf. Tyrian/BL1184).
- v3 re-joined (ABT_EN mirrors ×4 tables; `Ἱεροσολυμίτης` gentilic in meanings + categories). Reconciliation validated: override counts == `EN_variants` per lexeme in both versions.
- **Judgment items recorded, no EN change**: `Ἀσιανός` keeps `Asia` (modern `Asian` would mislead; esvuk16 prints Asians, BSB Asia); `Ἀδραμυττηνός` keeps `Adramyttium` (adjective modifies the ship, Acts 27:2) — decision notes appended to their masters' exception notes.
- The translit-EN cohort (Gadarenos, Galilaios, Gergesenos, Samareitis) deliberately kept — honest uncertainty markers.
- **Class closed**: all 45 NT gentilic lexemes now conform to the settled rule.

## Post-fix hygiene pass (2026-12-18, mechanical — no rendering changes)

While diffing a stale pre-fix snapshot (`word_name_map_v2.tsv` at the repo root, since deleted), four metadata defects were found and fixed in place:

1. **Quote-free convention restored** — 7 cells written during cases 4–5 contained embedded `"` characters (both `name_master.tsv`, both `word_name_map.tsv`, `fixes_log.tsv`). All stripped; citation phrases now use 『…』 (e.g. 『people of Tyre』). Whole-dataset audit: 0 quote characters.
2. **Missing `language` header label** — both `name_master.tsv` headers named 14 columns over 15-column data rows; final column added as `language`.
3. **Empty `language` values** — 15 NT rows (11 in v2, 4 in v1, all from the v2 NT-adjective gentilic class) had `(empty)`; filled `greek` (all NT rows are Greek — deterministic, no semantic change; 15 `fixes_log` rows under fix_no 6).
4. **Trailing empty tab fields** — 2 `fixes_log.tsv` rows trimmed to the standard 9-field width.

After the hygiene pass: every deliverable is uniform-width, quote-free, UTF-8/LF.

## Follow-up leads (logged during all five cases; not yet scheduled — user works one-by-one)

1. **1 Chr 6 reflow window sweep** — ref keys ≈ 6:20–30 (also the Exodus region class): one-shot lexemes with `default-22`-sourced EN, vulnerable to the English-vs-和合本 numbering offset (~15 verses in the 1 Chr 6 region).
2. **Explicit numbering-scheme map** — write DB-English vs reference-和合本 verse-number correspondence into the rebuild docs, for every divergent region.
3. ~~**Ναζωραῖος** — EN "Nazareth" likely mislabeled (demonym, not place)~~ — **resolved as Case 6 above** (template for lead 4).
4. ~~**Demonym-as-city survey**~~ — **built and executed**: survey as [`06_nt_gentilic_demonyms_survey.md`](../06_nt_gentilic_demonyms_survey.md) (+ facts/verdicts TSVs), then applied as **Case 7** above. Class closed.
5. **Stray-cantillation grep** — master lexemes scanned for marks U+0591–U+05C7 (case-4's `ושׁני֜` had one; others may lurk).
6. **Provisional as audit priority bucket** — grep all `provisional` master rows (half the five cases were flagged there already).

## Conventions for future fixes

- Changes are applied one case at a time, only after the user's manual check (working mode agreed 2026-12-18).
- Every change lands simultaneously in: both versions' `word_name_map.tsv` **and** `name_master.tsv`, then the four v3 join tables keyed `(testament, lexeme)` — if a lexeme key changes (e.g. stripping the case-4 stray mark `֜`), all four v3 tables plus both word maps must be re-keyed in the same pass.
- `fixes_log.tsv` gains one row per changed cell record; the follow-up md case section gets a `✅ FIXED` block with before-values preserved.
