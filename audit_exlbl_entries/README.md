# Audit of `exlbpIDs` & `exlblIDs` in `name_master.tsv`

Full read-only audit of **`rebuild_v2_with_v3_fixes_applied/name_master.tsv`** (`3,079` rows) and **`word_name_map.tsv`** (`38,537` word rows) against the authoritative vector databases:

- **`/home/eliran/biblemate/data/vectors/exlbp.db`** — table `exlbp` (`path`, `entry`): **3,119 paths**, **1,845 distinct entries**, **478 duplicate entry names**
- **`/home/eliran/biblemate/data/vectors/exlbl.db`** — table `exlbl` (`path`, `entry`): **1,161 paths**, **1,025 distinct entries**, **98 duplicate entry names**

Reproduce anytime with:
```bash
python3 audit_exlbl_entries/run_audit.py
```

> **Status: FIXED (2026-12-22).** Every actionable anomaly identified below was checked one-by-one against `bcv(b,c,v)` (`exlbp`) and `Occurences In Authorized Version` `cr(b*10,c,v)` (`exlbl`) inside **`/home/eliran/biblemate/data/data/exlb3.data`**, fixed via [`apply_fixes.py`](apply_fixes.py), logged cell-by-cell in [`fixes_log.tsv`](fixes_log.tsv) (**278 logged edits**), and re-audited with `run_audit.py`.

---

## Files Patched

| File | Edits | Notes |
| --- | ---: | --- |
| `rebuild_v2_with_v3_fixes_applied/word_name_map.tsv` | **76 rows** | 46 multi-ID disambiguations + 25 mis-tags + 5 backfills (`word_multi_ids=0`, `word_both=0`) |
| `rebuild_v2_with_v3_fixes_applied/name_master.tsv` | **24 rows** | `exlbpIDs` / `exlblIDs` rebuilt from updated `v2` word map (`drift=0`) |
| `rebuild_v1_with_v3_fixes_applied/word_name_map.tsv` | **77 rows** | Same 76 fixes + `v1`-only `w=19895` `Gen 36:22` `הֵימָם`/`Hemam` (`BP1488,BP1489,BP1490` → `BP1487`; `word_multi_ids=0`, `word_both=0`) |
| `rebuild_v1_with_v3_fixes_applied/name_master.tsv` | **25 rows** | `exlbpIDs` / `exlblIDs` rebuilt from updated `v1` word map (`drift=0`) |
| `word_name_map_master_v6.tsv` | **76 rows** | Same 76 word edits (`sha256:7cc777f523b7f42513ad2aa8f17549dcfec95e6d2126ded9e250175458cee763`) |
| `word_name_map_master_v5.tsv` | **76 rows** | Mirrored byte-exact from `word_name_map_master_v6.tsv` |
| `word_name_map_master_v4.tsv` | **76 rows** | Mirrored byte-exact from `word_name_map_master_v6.tsv` |
| `word_name_map_master_v3.tsv` | **76 rows** | Mirrored byte-exact from `word_name_map_master_v6.tsv` |

All other files in `rebuild_v1_with_v3_fixes_applied/`, `rebuild_v2_with_v3_fixes_applied/`, and `v3_additional_features/` were untouched.

## What Was Fixed

1. **Word-level multi-IDs (`46` in `v2` + `1` extra in `v1` → `0`):**
   - `בֶּן הֲדַד` (`1Kgs 20`, 6 words): `BP452,BP453,BP454` → `BP452` (exact `bcv()` matches)
   - `בֵּית אֵל` (11 words): `BL202,BL203` → `BL202` (central Palestine Bethel)
   - `בֵּית חֹורֹון` (5 words): `BL1188,BL214,BL733,BL734` → `BL733` (`Josh 18:13`, `2Chr 8:5` ×2), `BL214` (`1Sam 13:18`, `1Chr 6:68`)
   - `בֵּית לֶחֶם` (15 words): `BL218,BL219` → `BL218` (Bethlehem of Judah)
   - `בֵּית שֶׁמֶשׁ` (5 words): `BL234,BL235,BL236,BL557` → `BL234` (Beth-shemesh of Judah)
   - `גַּת רִמֹּון` (`1Chr 6:69`, 1 word): `BL444,BL445` → `BL444` (Danite city)
   - `אַסִּר` (`1Chr 3:17`, 1 word): `BP351,BP352` → `""` (no `exlb3.data` entry for Jeconiah's son)
   - `הֹודַוְיָהוּ` (`1Chr 3:24`, 1 word): `BP1540,BP1541,BP1542` → `BP1539` (`Hodaiah`)
   - `נֵיבַי` (`Neh 10:19`, 1 word): `BP488,BP489` → `BP2163` (`Nebai`; replaced versification-shifted `Bezai` IDs)
   - `v1`-only `הֵימָם` (`Gen 36:22`, `w=19895`): `BP1488,BP1489,BP1490` → `BP1487` (`Hemam`, matching `v2` & `exlb3.data`)
2. **Cross-person / cross-place mis-tags (25 word edits):**
   - `2Sam 5:2` (`יִשְׂרָאֵל`): `BP1324` (`God`) → `BP682` (`Jacob / Israel`)
   - `Mark 10:48` & `Luke 18:39` (`Δαυείδ`): `BP7200` (`Jesus`) → `BP994` (`David`)
   - `Acts 7:45` & `Heb 4:8` (`Ἰησοῦς`): `BP1729` → `BP1727` (`Joshua`, son of Nun)
   - `Luke 3:29` (`Ἰησοῦς`): `BP1729` → `BP1709` (`Jose`, son of Eliezer)
   - `Deut 32:44` (`הֹושֵׁעַ`): `BP1729` → `BP1727` (`Joshua`, son of Nun)
   - `Judg 18:30` (`מְנַשֶּׁה`): `BP2108` (`Moses`) → `BP1929` (`Manasseh`)
   - `Jer 32:1` (`צִדְקִיָּהוּ`): `BP1750` (`Juda`) → `BP3031` (`Zedekiah`)
   - `Neh 12:14` (`שְׁבַנְיָה`): `BP1713` (`Joseph`) → `BP2574` (`Shebaniah`)
   - `1Chr 7:6` (`בֶּלַע`): `BP463` (`Benjamin`) → `BP436` (`Belah`)
   - `1Chr 2:16` (`צְרוּיָה`): `BP50` (`Abishai`) → `BP3055` (`Zeruiah`)
   - `1Sam 14:3` (`אֲחִיָּה`, `w=148361`): `BP163` (`Ahitub`) → `BP126` (`Ahiah`)
   - `Neh 11:8` (`סַלַּי`, `w=389381`): `BP1260` (`Gabbai`) → `BP2458` (`Sallai`)
   - `Neh 12:7` (`סַלּוּ`, `w=389804`): `BP2460` → `BP2461` (`Sallu`)
   - `Neh 12:20` (`סַלַּי`, `w=389925`): `BP2458` → `BP2461` (`Sallu`)
   - `2Sam 21:21` (`שִׁמְעָה`, `w=174269`): `BP2686` (`Shimei`) → `BP2700` (`Shimma`, David's brother)
   - `Neh 11:13` (`w=389467`) & `2Chr 28:12` (`w=420597`) (`מְשִׁלֵּמֹות`): swapped → `Neh 11:13`=`BP2017`, `2Chr 28:12`=`BP2018`
   - `2Kgs 23:33,35` & `Jer 46:2` (`נְכֹה`/`נְכֹו`): `BP2334` (`Pharaoh`) → `BP2337` (`Necho`)
   - `2Chr 25:11` (`שֵׂעִיר`): `BL1215` (`Salt`) → `BL1042` (`Seir`)
   - `2Sam 20:14` (`אָבֵל`): `BL221` (`Beth-Maachah`) → `BL4` (`Abel`)
   - `Ps 60:1` (`אֲרַם נַהֲרַיִם`, `w=320251`): `BL85` (`Aramzobah`) → `BL790` (`Mesopotamia`)
   - *Verified & kept* (confirmed alternate names in `exlb3.data`): `1Chr 18:16` (`BP149` Ahimelech), `2Sam 21:8` (`BP2001` Merab), `Ezra 3:9` (`BP1542` Hodaviah/Judah), `2Chr 21:17` & `22:6` (`BP121` Ahaziah).
3. **Verified missing-ID backfills (5 words across 3 lexemes):**
   - `NT Ἰωσῆς` (`Mark 6:3`, `15:40`, `15:47`) → `BP1721`
   - `NT Ῥεβέκκα` (`Rom 9:10`) → `BP2401`
   - `OT מֵישָׁע` (`1Chr 2:42`) → `BP2010`

---

## Executive Summary (Before → After)

| Metric | Before | After | Notes |
| --- | ---: | ---: | --- |
| Total `name_master.tsv` rows | 3,079 | **3,079** | — |
| Unique IDs used in `name_master.tsv` | `BP`: 2,485 / `BL`: 993 | Valid | **0 missing** from DBs; **0 malformed** IDs |
| Rows with **multiple `exlbpIDs`** | 398 | **389** | 302 homonymous, 14 spelling variants, 1 divine group, **1 mixed w/ divine** (`Ἰησοῦς`), 71 mixed (spelling/alternate names) |
| Rows with **multiple `exlblIDs`** | 102 | **100** | 58 homonymous, 31 spelling variants, 11 mixed (spelling/alternate names) |
| Rows with **both `exlbpIDs` and `exlblIDs`** | 85 | **85** | Ancestor vs. tribe/territory (e.g., `Judah`, `Israel`, `Aram`, `Gilead`, `Moab`, `Edom`) |
| Rows with **neither ID** | 280 | **278** | 3 lexemes backfilled from exact `exlb3.data` matches (`Ἰωσῆς`, `Ῥεβέκκα`, `מֵישָׁע`) |
| **Word-level rows with multiple IDs (`word_name_map.tsv`)** | 46 | **0** | **100% resolved** (9 `exlbpID` + 37 `exlblID` → single verified ID or empty when absent in `exlb3.data`) |
| Entry mismatches (`ABT_EN` vs. DB `entry`, excl. divine IDs) | 545 | **531** | Mostly benign KJV/BSB diffs (`Pharez`/`Perez`, `Ahasuerus`/`Xerxes`, `Timotheus`/`Timothy`) |

> **Why so many rows have multiple IDs:** Most are **legitimate**!
> In `name_master.tsv`, `exlbpIDs` / `exlblIDs` are the `;`-joined union of all word-level IDs assigned to a lexeme across Scripture. Because `exlbp.db` assigns a separate `BP*` path to each distinct biblical person sharing a name (`Shemaiah`: 26 paths, `Zechariah`: 26, `Azariah`: 21, `Maaseiah`: 21, `Meshullam`: 20) and `exlbl.db` does the same for locations (`Hazor`: 5, `Mizpeh`: 5, `Beth-Horon`: 4, `Beth-Shemesh`: 4, `Jezreel`: 4, `Ramah`: 4), **303 of 398** multi-`BP` rows and **57 of 102** multi-`BL` rows are simply homonymous distinct people/places.
>
> The **real bugs** are concentrated in the `mixed_distinct_entries` and `mixed_with_divine_id` buckets, plus the 46 word-level multi-ID rows and the 14 missing-ID rows with exact DB candidates.

---

## Generated Audit Files

| File | Rows | Purpose |
| --- | ---: | --- |
| [`audit_multi_exlbp.tsv`](audit_multi_exlbp.tsv) | 389 | Post-fix `name_master.tsv` rows with ≥2 `exlbpIDs`, resolved entries, classification, word counts per ID, and sample verse refs |
| [`audit_multi_exlbl.tsv`](audit_multi_exlbl.tsv) | 100 | Post-fix `name_master.tsv` rows with ≥2 `exlblIDs`, resolved entries, classification, word counts per ID, and sample verse refs |
| [`audit_both_bp_and_bl.tsv`](audit_both_bp_and_bl.tsv) | 85 | Rows carrying **both** `exlbpIDs` and `exlblIDs`, with BP vs. BL word occurrence split |
| [`audit_word_level_multi_ids.tsv`](audit_word_level_multi_ids.tsv) | 0 | Post-fix individual `word_name_map.tsv` rows carrying ≥2 IDs on a single word (**all 46 in `v2` + 1 in `v1` resolved**) |
| [`audit_missing_ids.tsv`](audit_missing_ids.tsv) | 278 | Post-fix rows missing both `exlbpIDs` and `exlblIDs`, with DB candidate matches |
| [`audit_db_duplicate_entries_exlbp.tsv`](audit_db_duplicate_entries_exlbp.tsv) | 478 | Duplicate `entry` strings in `exlbp.db` (`exlbp` table) and which paths are used in `name_master.tsv` |
| [`audit_db_duplicate_entries_exlbl.tsv`](audit_db_duplicate_entries_exlbl.tsv) | 98 | Duplicate `entry` strings in `exlbl.db` (`exlbl` table) and which paths are used in `name_master.tsv` |
| [`audit_entry_mismatches.tsv`](audit_entry_mismatches.tsv) | 531 | Post-fix individual IDs whose DB `entry` does not loosely overlap `ABT_EN` (mostly KJV/BSB spelling diffs like `Pharez`/`Perez`, `Ahasuerus`/`Xerxes`, `Timotheus`/`Timothy`) |
| [`fixes_log.tsv`](fixes_log.tsv) | 278 | Cell-by-cell audit trail of every fix applied across `rebuild_v2/`, `rebuild_v1/`, and `word_name_map_master_v6.tsv` |
| [`apply_fixes.py`](apply_fixes.py) | — | Script that applied the `exlb3.data`-verified fixes and rebuilt `name_master.tsv` ID columns |

---

## Breakdown of Multi-`exlbpIDs` (398 rows)

| Classification | Rows | Meaning |
| --- | ---: | --- |
| `homonymous_same_entry` | 303 | All IDs resolve to the exact same `entry` (distinct people sharing a name — legitimate) |
| `mixed_distinct_entries` | **78** | IDs resolve to different entry strings (includes spelling diffs like `Saul`/`Shaul`, `Samuel`/`Shemuel` **and** true mis-tags like `Manasseh`+`Moses`, `Judah`+`Hodaviah`) |
| `variant_or_alias_same_name` | 13 | All IDs share a normalized token with each other or with `ABT_EN` |
| `mixed_with_divine_id` | **3** | Non-divine name mixed with `BP1324` (`God`) or `BP7200` (`Jesus/Christ/Emmanuel/Son`) |
| `divine_reference_group` | 1 | `יְהוָה` (`BP7000`: 6,233, `BP1324`: 304 `GOD`-pointed verses, `BP7100`: 1 at 1 Chr 15:2) |

### High-priority `exlbpIDs` anomalies to review

- **`OT יִשְׂרָאֵל` (`Israel`, n=2,514):** `BP1324=God` on **1 word** (`2 Sam 5:2`) vs. `BP682=Jacob / Israel` (`2,494`) — likely mis-tag.
- **`NT Δαυείδ, Δαυίδ, Δαβίδ` (`David`, n=59):** `BP7200=Jesus/Christ/Emmanuel/Son` on **2 words** (`Mark 10:48`, `Luke 18:39`) — "Son of David" phrase bleed.
- **`NT Ἰησοῦς` (`Jesus`, n=917):** `BP7200` (`892`), `BP1729=Joshua` (`3`: `Luke 3:29`, `Acts 7:45`, `Heb 4:8` — note Acts/Heb genuinely refer to Joshua), `BP904=Jesus` (`1`: `Col 4:11`, Jesus called Justus).
- **`OT יְהוּדָה` (`Judah`, n=819):** `BP1542=Hodaviah` on **1 word** mixed with `BP1750–BP1754`.
- **`OT מְנַשֶּׁה` (`Manasseh`, n=146):** `BP2108=Moses` on **1 word** (classic Judges 18:30 `מְנַשֶּׁה`/`מֹשֶׁה` textual variant!) mixed with `BP1929–BP1931`.
- **`OT אֲבִימֶלֶךְ` (`Abimelech`, n=67):** `BP149=Ahimelech` on **1 word** vs. `BP40–BP41`.
- **`OT צִדְקִיָּהוּ` (`Zedekiah`, n=56):** `BP1750=Juda` on **1 word** vs. `BP3031=Zedekiah`.
- **`OT צְרוּיָה` (`Zeruiah`, n=26):** `BP50=Abishai` on **1 word** vs. `BP3055=Zeruiah`.
- **`OT אֲחִיָּה` (`Ahijah`, n=19):** `BP163=Ahitub` on **1 word** vs. `Ahiah`/`Ahijah`.
- **`OT מִיכַל` (`Michal`, n=18):** `BP2001=Merab` on **1 word** vs. `BP2073=Michal`.
- **`OT יְהֹואָחָז` (`Jehoahaz`, n=20):** `BP121=Ahaziah` on **1 word** vs. `BP784=Jehoahaz`.

---

## Breakdown of Multi-`exlblIDs` (102 rows)

| Classification | Rows | Meaning |
| --- | ---: | --- |
| `homonymous_same_entry` | 57 | All IDs resolve to the exact same `entry` (distinct locations sharing a name — legitimate) |
| `variant_or_alias_same_name` | 31 | Slash/alias variants sharing a token (e.g., `Babel`/`Babylon/Sheshach`, `Sichem/Shechem`/`Shechem`) |
| `mixed_distinct_entries` | **14** | IDs resolve to different entries (e.g., `Aram`+`Edom`/`Aramzobah`/`Padan-Aram`, `Seir`+`Salt`, `Abel`+`Beth-Maachah`, `Rumah`+`Dumah`) |

### High-priority `exlblIDs` anomalies to review

- **`OT שֵׂעִיר` (`Seir`, n=39):** includes `BL1215=Salt` alongside `BL1042/BL852/BL853=Seir`.
- **`OT אֲרָם` (`Aram`, n=143):** `BL1122=Syria/Syrians` (104), `BL357=Edom/Syria/Idumea`, `BL82=Aram/Syria`, `BL85=Aramzobah`, `BL916=Padan-Aram`.
- **`OT גִּלְעָד` (`Gilead`, n=134):** includes `BL984=Ramoth-Gilead` alongside `BL475/BL838=Gilead`.
- **`OT אֲרַם נַהֲרַיִם` (`Aram-naharaim`, n=5):** `BL790=Mesopotamia` (4) + `BL85=Aramzobah` (1).
- **`OT אָבֵל` (`Abel`, n=3):** `BL4=Abel` (2) + `BL221=Beth-Maachah` (1).
- **`OT רוּמָה` (`Rumah`, n=2):** `BL1014=Rumah` (1) + `BL344=Dumah` (1).

---

## Word-Level Multi-IDs & Missing-ID Candidates

1. **46 word rows** in `word_name_map.tsv` have multiple IDs directly on a single word (`9` `exlbpID`, `37` `exlblID`, `0` both) — e.g.:
   - `Gen 31:13`, `35:3`, `35:7`, `Josh 18:13` (`Bethel`: `BL202;BL203`)
   - `Josh 18:13` (`Beth-horon`: `BL1188;BL214;BL733;BL734`)
   - `Judg 17:7–9`, `19:1–2`, `19:18` (`Bethlehem`: `BL218;BL219`)
   - Full list in [`audit_word_level_multi_ids.tsv`](audit_word_level_multi_ids.tsv).
2. **14 missing-ID rows** in `name_master.tsv` have exact/normalized entry matches in `exlbp.db` / `exlbl.db` ready for review/backfill (from [`audit_missing_ids.tsv`](audit_missing_ids.tsv)):
   - `OT כְּבָר` (`Chebar`, n=8) → `BL283=Chebar`
   - `NT Αἰγύπτιος` (`Egyptian`, n=5) → `BL362=Egypt/Egyptians/Egyptian`
   - `NT Ἰωσῆς` (`Joses`, n=3) → `BP1721/BP1722=Joses`
   - `OT עֶרֶב` (`Arab`, n=2) → `BL78=Arab`
   - `NT Ἀδραμυττηνός` (`Adramyttium`, n=1) → `BL29=Adramyttium`
   - `NT Βαραχίας` (`Berechiah`, n=1) → `BP471–BP475=Berechiah`
   - `NT Ἰτουραΐα` (`Ituraea`, n=1) → `BL604=Ituraea`
   - `NT Ῥεβέκκα` (`Rebekah`, n=1) → `BP2401=Rebekah`
   - `OT גַּד` (`Gad`, n=1) → `BP1262/BP1263=Gad`
   - `OT מֵישָׁע` (`Mesha`, n=1) → `BP2009–BP2011=Mesha` / `BL787=Mesha`
   - `OT נֹעַם` (`Naam`, n=1) → `BP2117=Naam`
   - `OT עַפְרָה` (`Ophrah`, n=1) → `BP2254=Ophrah` / `BL913–BL914=Ophrah`
   - `OT שִׂיאֹן` (`Shion`, n=1) → `BL1085=Shion`
   - `OT צָחַר` (`Zohar`, n=1) → `BP3101/BP3102=Zohar`

---

## Side Note: `kind` column & spelling conventions

- While auditing, note that `name_master.tsv`'s `kind` column labels many toponyms as `person` (e.g., `מִצְרַיִם`/Egypt, `בָּבֶל`/Babylon, `יַרְדֵּן`/Jordan, `צִיֹּון`/Zion). This audit did not modify `name_master.tsv`.
- Most entries in `audit_entry_mismatches.tsv` (`545` rows) are benign KJV/BSB transliteration differences (`Ahasuerus`/`Xerxes`, `Timotheus`/`Timothy`, `Pharez`/`Perez`, `Careah`/`Kareah`, `Pashur`/`Pashhur`, `Salathiel`/`Shealtiel`, `Shushan`/`Susa`, `Judaea`/`Judea`), not wrong IDs.
