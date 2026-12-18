# Follow-up: suspect lexeme → ABT_EN pairs in `rebuild_v2_with_v3_fixes_applied/name_master.tsv`

**Date**: 2026-12-18
**Source of the flags**: the v3 `name_meanings.tsv` generation pass (8 parallel slices over all 3,079 master rows); flagged during spot-reading, then re-verified here against `rebuild_v2_with_v3_fixes_applied/name_master.tsv` and `rebuild_v2_with_v3_fixes_applied/word_name_map.tsv` on 2026-12-18.

**Scope**: 5 master rows whose `lexeme` and `ABT_EN`/`ABT_TC` look mutually inconsistent. All five are **low-count rows (1–2 occurrences)**, so the fix is cheap and targeted. Key convention: joins are on `(testament, lexeme)`; the word-level `word_name_map.tsv` rows (keyed `(Book, WordID)`, column `Lexeme`) are the per-occurrence record, and `rebuild_v2_with_v3_fixes_applied/name_overrides_by_verse.tsv` holds per-verse overrides.

**Verified not actually problems** (mentioned by the agents but fine on inspection): `דּוּמָה` → `Dumah/度瑪` (true Dumah, son of Ishmael, Gen 25:14) and `בָּרָק` → `Barak/巴拉` (Jdg 4) and NT `Βαράκ` → `Barak/巴拉` (Heb 11:32).

## The five suspect rows

### 1. `אָבֵל הַשִּׁטִּים` → `Moab / 摩押`  (OT, count 1, status bsb)

> **✅ FIXED 2026-12-18 (user-confirmed).** Both `rebuild_v1_with_v3_fixes_applied/` and `rebuild_v2_with_v3_fixes_applied/`: word-map row Num 33:49 WordID 91243 → EN `Abel-shittim`, TC `亞伯‧什亭`, `exlblID` `BL815`(Moab) → **`BL10`** (`Abel-Shittim/亞伯‧什亭` — the correct anchor already exists in `index2_label_dicts.tsv`; nothing needed in the reference tree), evidence `code;manual-fix-2026-12-18;user-confirmed;prev-token:Moab;prev-exlbl:BL815`, notes updated; master row EN/TC/exception/exlblIDs updated likewise. The v3 join tables (`name_meanings`, `name_categories`, `name_first_occurrence`, `name_transliterations`) were updated in the same pass: ABT_EN `Abel-shittim`, meaning `meadow of acacias / 橡樹草場` (was Moab's gloss), category `gentilic` → `toponym`.

| Evidence | Value |
|---|---|
| Master row (before) | `אָבֵל הַשִּׁטִּים \|\| OT \|\| person \|\| 1 \|\| Moab \|\| 摩押 \|\| bsb` |
| Word-map row (before) | Numbers 33:49, WordID 91243, Word `אָבֵ֣ל הַשִּׁטִּ֑ים`, EN `Moab`, TC `摩押`, exlblID `BL815`, Confidence **A**, evidence `code;token:Moab;row-rcuv2011t;exlb-id` |
| Verse overrides | none for Num 33:49 |

**Original problem**: Abel-hash-shittim (the Israelites' campsite at Shittim) is a distinct place from Moab. The word-map row paired the place word with the verse's `Moab` reference row at top (A) confidence because the reference-row token in that verse was `Moab` — an upstream reference-file tokenization/pairing issue, inherited by both EN and TC.

### 2. `רוּמָה` → `Dumah / 度瑪`  (OT, count 2, status bsb)

> **✅ FIXED 2026-12-18 (user-approved, Option A — the Simon/Peter-style per-verse disambiguation pattern).**
> 1. `name_master.tsv` (both versions): default `Dumah/度瑪` → **`Rumah/魯瑪`** — the reading that is certainly this lexeme's own (2 Kgs 23:36, mother of King Jehoahaz; 和修 魯瑪). Exception note documents the full rationale (below).
> 2. `name_overrides_by_verse.tsv` (both versions): **new per-verse override row** at Josh 15:52 (WordID 122070) → `Dumah/度瑪`, evidence `code;token:Dumah;row-rcuv2011t;exlb-id;manual-fix-2026-12-18;user-confirmed;note:db-lemma-ר/ד-slip-per-05-followup-case2`. The 2 Kgs 23:36 occurrence already had a matching override (Rumah/魯瑪).
> 3. Word-map rows **untouched** — both were already correct (`Dumah/度瑪` at Josh, `Rumah/魯瑪` at 2 Kgs).
> 4. v3 tables re-joined: meanings → `Rumah/魯瑪`, meaning re-derived from the true root רוּם: **`height; elevation` / 高地** (semantic; the previous "silence; stillness" was Dumah-based); first-occurrence/transliterations EN updated; category `person` unchanged.
>
> **Rationale** (discussed and settled 2026-12-18): translations print `Dumah` at Josh 15:52 because standard editions and lexica (BDB, HALOT) place the Judahite hill-country town (Arab / Dumah / Eshan) under `דּוּמָה`; the morphology DB's `רוּמָה` lemma there is almost certainly a ר/ד lemmatization or graphic slip (ר ↔ ד is the classic single-stroke Hebrew misreading). `רוּמָה` as a name certainly exists only at 2 Kgs 23:36.
> **Cross-check note while auditing**: v1's override file has 2 rows (יָהְצָה Josh 13:18 / 21:36, TC 雅雜) absent from v2 — verified intentional: v2 updated the TC to 和修 雅哈撒, making the word rows and the lexeme default converge, so the per-verse overrides were absorbed. No defect.

| Evidence | Value |
|---|---|
| Master row (before) | `רוּמָה \|\| OT \|\| person \|\| 2 \|\| Dumah \|\| 度瑪 \|\| bsb` |
| Word-map row 1 (kept) | Joshua 15:52, Word `רוּמָ֖ה`, EN `Dumah`, TC `度瑪`, Confidence **A**, evidence `code;token:Dumah;row-rcuv2011t;exlb-id` |
| Word-map row 2 (kept) | 2 Kings 23:36, Word `רוּמָֽה`, EN `Rumah`, TC `魯瑪`, Confidence **A**, evidence `code;token:Rumah;row-rcuv2011t;exlb-id` |

**Problem**: the two occurrences **disagree** (Dumah at Josh 15:52 vs Rumah at 2 Kgs 23:36 — 魯瑪 at the Kings verse is the correct Rumah, mother of King Jehoahaz; Dumah is a different Judahite/son-of-Ishmael name). The master aggregate picked `Dumah/度瑪` (1–1 tie broken the wrong way), so one of the two word rows is wrong: Joshua 15:52 is a Judahite town list — 和修 Josh 15:52 for this town should be checked (possibly 利瑪 or 音臨?). Likely the ref row paired at Josh 15:52 came from a neighboring Dumah row in the verse list.

**Suggested fix**: verify 和修 Josh 15:52 (town in the hill country, among Dumah's neighbours — Dumah *is* in Josh 15:52's list! `דּוּמָה` itself is in that verse); decide which lexeme the ref token belonged to, fix the pairing, regenerate the master row (expected default `Rumah` / 魯瑪) plus per-verse overrides for the remaining verse.

### 3. `בְּדָן` → `Barak / 比但`  (OT, count 2, status bsb)

> **✅ FIXED 2026-12-18 (user-approved — case-2 precedent applied).** Data re-verification first changed the diagnosis: a per-verse override for 1 Chr 7:17 → `Bedan/比但` **did already exist** in both versions (the original report missed it — it grepped the overrides file with book *names*; the file uses book *numbers*). The word-level output was therefore already correct at both verses: 1 Sam 12:11 = `Barak/比但` (BSB prints Barak there), 1 Chr 7:17 = `Bedan/比但`. What remained wrong was only the **lexeme-level default** `Barak/比但` — an impossible pair (Barak is BSB's variant EN; 比但 is Bedan's TC). As applied:
> 1. `name_master.tsv` (both versions): default `Barak` → **`Bedan`** (TC 比但 unchanged — 和合本 reads 比但 at *both* verses), exception note rewritten with the full rationale below.
> 2. `name_overrides_by_verse.tsv` (both versions): the 1 Chr 7:17 override row **removed** (it is now the default), and a new override row added at **1 Sam 12:11** (WordID 147464) → `ABT_EN=Barak, ABT_TC=比但`, evidence `code;token:Barak;row-rcuv2011t;exlb-id;manual-fix-2026-12-18;user-confirmed;note:en-per-bsb-lxx-barak-vs-hebrew-bedan-per-05-followup-case3`. Per-word output is bit-identical to before; the override file row-count is unchanged (−1 +1).
> 3. Word-map rows untouched.
> 4. v3 tables re-joined: meanings → `Bedan/比但`, meaning **`uncertain in lexicography; possibly related to Dan (judging) or a form of Abdon` / 意思不明；可能與但（審判）或押頓縮形有關** (confidence `uncertain` — the previous "lightning/閃電" was Barak-based); category `person` unchanged; EN updated in first-occurrence and transliterations tables.
>
> **Rationale — why most modern translations print Barak at 1 Sam 12:11** (discussed and settled 2026-12-18):
> - **The Greek LXX reads Βαρακ (Barak)** — the translator's Hebrew Vorlage evidently had בָּרָק; this is the strongest external witness and the one most modern translations (NIV, NLT, GNT, BSB) follow.
> - **Chronology of the deliverers**: Samuel's list runs Jerubbaal (Gideon) → ? → Jephthah → Samuel, and Judges 4–5 puts **Barak** exactly in that slot. A judge named "Bedan" exists in no tradition or narrative anywhere — the only other Bedan (1 Chr 7:17) is a Manassite, not a judge — so a name with zero narrative support looks like a corruption.
> - **Counter-consideration, kept honest**: the MT consonants read בְּדָן, some scholars defend the reading (e.g. as a shortened/dialectal form of *Abdon*, Judg 12:13, or "son of Dan"), which is why KJV/ESV keep Bedan and 和合本/和修 print 比但. Hence this is treated as a legitimate manuscript-divergence rendering, not an error: **EN per BSB (Barak at that verse), TC per 和合本 (比但), with the disagreement carried by the per-verse override** — exactly the dataset's dual-convention design.

| Evidence | Value |
|---|---|
| Master row (before) | `בְּדָן \|\| OT \|\| person \|\| 2 \|\| Barak \|\| 比但 \|\| bsb` |
| Word-map row 1 (kept) | 1 Samuel 12:11, WordID 147464, Word `בְּדָ֔ן`, EN `Barak`, TC `比但`, Confidence A, evidence `token:Barak;row-rcuv2011t` |
| Word-map row 2 (kept) | 1 Chronicles 7:17, WordID 395236, Word `בְּדָ֑ן`, EN `Bedan`, TC `比但`, Confidence A, evidence `token:Bedan;row-rcuv2011t;exlb-id` |

**Problem**: internal inconsistency *and* a cross-lexeme contamination. 1 Chr 7:17 reads correctly `Bedan / 比但`. At 1 Sam 12:11 the paired token was `Barak`, producing `EN Barak` for the whole master row while `TC 比但` (Bedan) stayed from the other occurrence — an impossible pair (Barak/比但 belongs to two different lexemes). Translations differ at 1 Sam 12:11: some read בָּרָק "Barak", several read בְּדָן "Bedan" — **BSB reading needs verification first**.

**Suggested fix**: check the BSB cell at 1 Sam 12:11. If BSB prints `Barak` there, set the masters' default to `Bedan/比但` and add a per-verse override row (1 Sam 12:11 → `Barak`) in `name_overrides_by_verse.tsv` with EN-vs-default noted; if BSB prints `Bedan`, fix the ref pairing and regenerate. Either way the master row's current `Barak` default is wrong.

### 4. `ושׁני֜` → `Gershom / 約珥`  (OT, count 1, status bsb)

> **✅ FIXED 2026-12-18 (user-approved, Option A).** `Gershom / 約珥` → **`Vashni / 瓦示尼`**, lexeme key cleaned (`ושׁני֜` → `ושׁני`, stray cantillation mark U+059C stripped) through both versions' word maps + masters and all four v3 tables; word row confidence `B` → `C` (curated, per the pipeline taxonomy) with full provenance; index2 anchor **`BP1647` kept** (its label, `Joel/Vashni 約珥`, is the *person id* both readings agree on). Meaning re-derived: `second` / 第二 (`semantic`, annotated with the ordinal-reading note). Full discussion below.

#### The base text — what ABT's Hebrew actually has at this clause

The morphology DB word list (English-numbered 1 Chr 6:28):

```
וּבְנֵי שְׁמוּאֵל  הַבְּכֹר  וַשְׁנִי  וַאֲבִיָּה
"And the sons of Samuel: the firstborn Vashni(wa-šeni), and Abijah."
```

Word `וַשְׁנִ֖י`, morphology `nmpr.m.sg.a`, gloss **Vashni**. **The verse contains neither יוֹאֵל (Joel) nor גֵּרְשֹׁם (Gershom).** The base text permits exactly one self-consistent name reading — this is why the ABT translation already printed Vashni.

#### The translations, one by one

| Translation | Rendering | Reading of `וַשְׁנִי` |
|---|---|---|
| **KJV (1611)** | "The sons of Samuel; the firstborn **Vashni**, and Abiah." | **Personal name** — the reading ABT's own base text supports (no Joel word in the clause) |
| **NIV / NLT / GNT** | "The sons of Samuel: **Joel** the firstborn and Abijah **the second**." | Ordinal + implicit base-text variant: these read `וַשְׁנִי` as `וַשֵּׁנִי` "and the second (son)" **and supply Joel as the firstborn** — a base whose clause starts `יוֹאֵל בְּכוֹרוֹ וַשֵּׁנִי אֲבִיָּה`, harmonising with 1 Sam 8:2 (firstborn = Joel). Your DB has no such Joel word; "Joel the firstborn" is not translatable from the ABT base text. |
| **ESV / NRSV** | "Joel his firstborn, the second Abijah." | Same ordinal reading as NIV (Joel supplied). |
| **和合本** | 「撒母耳的兒子：**長子約珥，次子**亞比雅。」 | Ordinal, no name reads 次子 — Joel is named (supplied), the word itself is a common adjective |
| **和修 (RCUV)** | same 次子 structure | same |
| **ABT** | prints **Vashni** (per the row's own exception note) | Name — faithful to the clause as the base text stands |

**Why no modern translation prints Gershom**: none of the traditions connect ושני to Gershom. Its only provenance is mechanical (below).

**How Option A should be translated** (and what was therefore written into the data):
- EN column → **`Vashni`** — the names data now agrees with the ABT printed text and the KJV-style reading of the clause as it stands: *The sons of Samuel: the firstborn Vashni, and Abijah.*
- TC column → **`瓦示尼`** — the transliteration of Vashni. Both 和合本 and 和修 read the slot as 次子 and name no one, so no 和合本-base rendering exists; this falls into the same documented "BSB/ABT-anchor, 和合本-elides" class as the existing BSB-anchored C-rows (e.g. the Pharaoh rows where RCUV elides). *(If the ABT TC text prints a different transliteration at this verse, tell me the string and I'll align the column — one-line change.)*
- Reader consequence (unchanged by this fix; it is a property of the base text): under the name reading, Joel is not named in this verse (he is named as firstborn at 1 Sam 8:2) — the classic KJV harmonisation question.

#### Root cause of the Gershom artifact — fully traced (verse-key collision in the 1 Chr 6 reflow region)

1. The DB is **English-numbered**; the reference file is **和合本-numbered**; in 1 Chr 6 the two schemes diverge by ~15 verses.
2. Evidence pair at the *same* key `13/6/28`: DB holds the Samuel-sons clause (`…הַבְּכֹר וַשְׁנִי וַאֲבִיָּה`); the reference file holds **`Jahath / Gershom / Levi`** (雅哈/革順/利未 — the Levi-genealogy line, English 6:43, where Gershom is a Levi-ancestor, not Moses' son).
3. The 22-file's verse-scoped derivation pooled the one-shot lexeme `ושני` over the shared key → pool contained `Gershom` → the 22-file's lexeme default became **`Gershom`**.
4. The rebuild's `default-22` assignment chain then inherited that default as **EN `Gershom`** (Confidence B, evidence `default-22`), while TC `約珥` came from the index2 anchor BP1647's label *"Joel/Vashni 約珥"* — taking the **Joel** side of an entry that is itself a both-readings label. Two independent artifacts, one row.

**Follow-up leads opened by this fix** (added to the audit list):
- **Sweep the whole 1 Chr 6 reflow window** (reference keys ≈ 6:20–30 vs the same DB keys — the offset spans at least 24–29) for other one-shot lexemes whose EN comes from `default-22`/co-occurrence at mis-paired keys.
- **Document the numbering schemes** (DB English vs reference 和合本) as an explicit reflow map in the rebuild docs — the Exodus region note exists; this is the same class found outside Exodus.

*(Original "Suggested fix" superseded by the ✅ FIXED block above.)*

| Evidence — before/after | Value |
|---|---|
| Master row before | `ושׁני֜ \|\| OT \|\| person \|\| 1 \|\| Gershom \|\| 約珥 \|\| bsb` — exception note: *"1 Chronicles 6:28 has no names-file cell. The english column is Gershom. The gloss is Vashni. Vashni is printed."* |
| Master row after | `ושׁני \|\| OT \|\| person \|\| 1 \|\| Vashni \|\| 瓦示尼 \|\| bsb` — exception note carries the full translations discussion + root-cause chain above |
| Word-map row before | 1 Chr 6:28, WordID 394196, Word `וַשְׁנִ֖י`, EN `Gershom`, TC `約珥`, Confidence **B**, evidence `code;default-22;index2-exact-label(BP1647);kind22` |
| Word-map row after | same WordID, EN `Vashni`, TC `瓦示尼`, Confidence **C** (curated), evidence `code;manual-fix-2026-12-18;user-confirmed;gloss:Vashni;index2-id:BP1647;prev-en:Gershom(default-22-artifact);prev-tc:約珥…`, BP1647 anchor kept |
| Verse overrides | none — single-occurrence lexeme, no conflict to disambiguate |

### 5. `Τύριος` → `people / 推羅`  (NT, count 1, kind gentilic, status **provisional**)

> **✅ FIXED 2026-12-18 (user-approved).** `people` → **`Tyrian`**; TC 推羅 and anchor BL1184 unchanged; status stays `provisional` (v2 adjective class convention — see below). Full discussion:

#### Mechanism of the original error

The verse cell at Acts 12:20 is BSB **"people of Tyre"** (reference row `44/12/20`: TC 推羅， bsb `people of Tyre`). The word `Τυρίοις` (dative plural) got zip-paired to that cell's first token — **`people`** — so a generic *gloss* became the tag, while the *name* content (Tyre) stood in the TC column only. One word, half of a phrase.

#### How the v2 NT-gentilic convention handles this class (census, 2026-12-18)

45 NT gentilic rows in the master. The dataset follows the **和修/和合本 cell each word's verses pair to** — no blanket rule:

- **人-form (5 rows)**, where the paired cell is itself the people-word: Ἰουδαῖος `Jews/猶太人` (glossary), Ῥωμαῖος `Romans/羅馬人`, Γαλιλαῖος `Galilaios/加利利人`, Φιλιππήσιος `Philippians/腓立比人`, Σαμαρεῖτις `Samareitis/撒馬利亞女人`.
- **City-form (40 rows)** — the dominant class, including `Σιδώνιος` = `Sidonian/西頓` immediately beside Τύριος in the same verse, plus Κορίνθιος `Corinthians/哥林多`, Λαοδικεύς `Laodiceans/老底嘉`, Μακεδών `Macedonia/馬其頓`, Κύπριος `Cyprus/塞浦路斯`, Σύρος `Syrian/敘利亞`, …

**Decision**: tag = the gentilic adjective (**`Tyrian`**), TC = city-form (推羅)， fully symmetric with the settled `Σιδώνιος = Sidonian/西頓` (v2-adjective pathway, evidence `v2adj-rcu`). The verse *text* keeps BSB's phrase "people of Tyre"; tag and phrase are different layers and need not match word-for-word (same as Jews/猶太人 tags over verses whose BSB text says "Judea").

**Status `provisional` kept deliberately**: Ῥωμαῖος and Σιδώνιος (both settled by v2/this work) still carry it — it is this class's normal state, meaning "pending the translator's book-level confirmation pass", not "known-wrong". The note was rewritten from *"No BSB row paired… Confirm the spelling"* to record the decision + precedent + census.

| Evidence | Value |
|---|---|
| Master row before | `Τύριος \|\| NT \|\| gentilic \|\| 1 \|\| people \|\| 推羅 \|\| provisional` |
| Master row after | `Τύριος \|\| NT \|\| gentilic \|\| 1 \|\| Tyrian \|\| 推羅 \|\| provisional` (note rewritten as above) |
| Word-map row before | Acts 12:20, WordID 72720, Word `Τυρίοις`, EN `people`, TC `推羅`, A, evidence `code;token:people;row-rcuv2011t;exlb-id` |
| Word-map row after | EN `Tyrian`; TC/anchor/Confidence unchanged; evidence + `manual-fix-2026-12-18;user-confirmed;prev-token:people(bsb-phrase-token)` |
| v3 tables | meanings EN/meaning → `Tyrian; Tyrian; of Tyre (the rock)`; category → `gentilic` (was `person` — corrected); first-occurrence & transliterations EN updated |
| Verse overrides | none — single occurrence |

**Census leads logged (for the follow-up audit, not fixed now)**:
1. `Ναζωραῖος` → EN "Nazareth" (13×) — the lexeme is the **demonym** (Nazarene 拿撒勒人-class), not the place; ~~looks mislabeled~~ **resolved as case 6 below**.
2. The broader **demonym-rendered-as-city class** (Ἱεροσολυμίτης → "Jerusalem", Κυρηναῖος → "Cyrene", Ἀντιοχεύς → "Antioch", …) deserves a one-time survey: choose tag-as-gentilic vs tag-as-city for the whole class at once, not piecemeal. **Case 6 below is the template; survey pending.**

*(Original "Problem / Suggested fix" text superseded by the ✅ FIXED block above. It read: EN had the generic token `people` from the BSB phrase "people of Tyre" while TC already had the name 推羅； suggested resolving under the v2 NT-adjective convention.)*

### 6. `Ναζωραῖος` → `Nazareth / 拿撒勒` (NT, count 13, kind gentilic, status bsb) — the lead from case 5's census

> **✅ FIXED 2026-12-18 (user-approved — case-6).** Master default `Nazareth` → **`Nazarene`**; TC 拿撒勒 kept (class convention — the paired tag cell, cf. `Sidonian/西頓`); anchor **BL878 kept** (as Τύριος keeps its town's BL1184); status `bsb` kept; 12 override rows carry the per-verse EN; sibling `Ναζαρηνός` kind `place` → `gentilic`. Full discussion:

#### Three sibling lexemes — the mislabel is provable from within the dataset

| Lexeme | kind | count | EN (before) | TC (before) | Word rows |
|---|---|---|---|---|---|
| `Ναζαρέθ, Ναζαρά` | place | 12 | Nazareth | 拿撒勒 | all `Nazareth` — **correct** (the town, BL878) |
| `Ναζωραῖος` | gentilic | 13 | **Nazareth** | 拿撒勒 | 2 = `Nazarene`/`Nazarenes` (pre-existing overrides), 11 = `Nazareth` |
| `Ναζαρηνός` | **place (wrong)** | 6 | Nazarene | 拿撒勒人 | all `Nazarene/拿撒勒人` — **correct** |

`ὁ Ναζωραῖος` is the person-adjunct demonym in every lexicon; it never denotes the town. The dataset itself proved the fix target: `Ναζαρηνός`'s six tag cells carry the demonym (`Nazarene/拿撒勒人`) unchanged, and BSB prints the true demonym at two verses (Mat 2:23 `Nazarene`, Act 24:5 `Nazarenes`) — the only reason those needed no fix was their pre-existing override rows.

#### Mechanism — case 5's phrase-token artifact, inverted in scale

Only **2 of 13** BSB verses print the demonym. The other **11** print the phrase form **"Jesus of Nazareth"**, and the tag aligns the word to the phrase token `Nazareth` — which then became the 22-file lexeme default (BSB-first fallback), outvoting the lexeme's own reading. Same mechanism as `Τυρίοις`/`people` (case 5), just with the phrase form dominant instead of marginal.

#### Changes applied

1. `name_master.tsv` (both): `ABT_EN` `Nazareth` → **`Nazarene`**; `TC` **拿撒勒 kept** per the settled class convention (TC follows the paired 和合本/和修 tag cell; bare-city TC is class-wide — 和合本's 人 suffix is segmented onto a neighbouring token, e.g. JOHN 18:5 拿撒勒人耶穌); anchor BL878 kept; status `bsb` kept; exception note rewritten; `EN_variants` 2 → 12.
2. `name_overrides_by_verse.tsv` (both): **removed** the Mat 2:23 row (its `Nazarene` now equals the default — word output bit-identical); **added 11 rows** for the phrase verses (Matt 26:71, Luke 18:37, John 18:5/7/19:19, Acts 2:22/3:6/4:10/6:14/22:8/26:9) → `Nazareth/拿撒勒`, evidence `…note:bsb-phrase-token-override-under-default-Nazarene-per-05-followup-case6`; Acts 24:5 `Nazarenes` row kept unchanged. Word-map rows **all untouched** (12 override rows + 1 default-covered row reproduce the prior 13 exactly).
3. `Ναζαρηνός` master (both): kind `place` → `gentilic` (its EN/TC were already the correct demonym pair; no other cell needed changing).
4. v3 tables: `Ναζωραῖος` meaning re-derived → `one from Nazareth; in Matt 2:23 linked by tradition to the netzer (branch) prophecy` / 拿撒勒人；馬太福音2:23傳統上亦連於「枝子」的預言 (semantic; the old text was the place gloss); ABT_EN mirrored in categories/first-occurrence/transliterations; `Ναζαρηνός` kind → gentilic and category `title` → `gentilic` (case-5-style class correction).

#### Why TC stays 拿撒勒 while the sibling carries 拿撒勒人

The two demonym lexemes ended TC-divergent purely by tag segmentation (`Ναζαρηνός`'s six tag cells happen to carry 人; `Ναζωραῖος`'s thirteen do not). The corrected TC default would ideally be 拿撒勒人 for both; but the class-wide rule settled in case 5 is **TC = the paired tag cell**, and unifying these two is exactly the pending class-survey question (lead 2) — flagged there rather than changed piecemeal here.

**Class-survey insight recorded (affects lead 2)**: the master's bare-city TC cells across the NT gentilics (古利奈, 安提阿, 塞浦路斯, 推羅 …) are likewise tag-artifacts, not the 和合本 verse readings (which typically read 古利奈**人** etc.). The earlier "40/45 city-form" case-5 census therefore described the *tag* layer; the survey must first build the per-verse facts table (BSB demonym vs "of X" phrase; 和合本 人-suffix placement) before fixing the class default — case 6 (this one) is its template.

## Cross-cutting observations for the audit

1. **All five are A/B-confidence word rows whose *pairing source* was wrong, not whose vote was wrong** — the same class as the upstream doubled-token issues fixed in Phase 0, but occurring at single-occurrence lexemes where the paired ref row for a verse was itself mis-assigned. A cheap audit heuristic: list every master row with `count ≤ 2` whose `ABT_EN` is not a substring of the intersection of its word-map rows' `EnglishName` values (i.e. master EN absent from *all* its word rows, or word rows disagreeing among themselves).
2. **TC column of the master can be wrong independently of EN** — see row 2 (度瑪 vs 魯瑪) and row 4 (約珥). When re-running these fixes, regenerate both columns from the corrected word rows; do not patch one column only.
3. **The `status` column flags half of these already** (`provisional` on Τύριος; note-vs-value contradiction on ושׁני) — worth grepping all `provisional` master rows as the priority bucket for this audit rather than only these five.
4. After fixing, re-run the three machine guards: Phase-7-style reconciliation (`name_master` counts sum = word-map rows), forbidden-TC check, and the v3 meanings/categories keys should be re-joined (the two v3 knowledge tables are keyed by `(testament, lexeme)` — if any lexeme key changes (e.g. stripping `֜`), update `v3_additional_features/name_meanings.tsv`, `name_categories.tsv`, `name_first_occurrence.tsv`, `name_transliterations.tsv` in the same pass).
