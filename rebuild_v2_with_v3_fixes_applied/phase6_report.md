# Phase 6 — curated Tier C / TC-fix application

## Inputs
- `phase6_tc_verdicts.tsv` — Cohort A hand verdicts (TC-empty Tier C lexemes), ~115 lines, each verified against RCUV (和修) verse text
- `phase6_curated_fixes.tsv` — Cohort B curated fixes (19 rows incl. 2 lexeme-wide excludes)
- `phase34_assign.py` re-run then single `phase6_apply.py` pass for cumulative state

## Final state (`word_name_map.tsv`)
- rows: **38,299** (from 38,500 spine; 201 excluded), EN-empty 0, NameType-empty 0, TC-empty 2 (escalated)
- Confidence: **A 35,735 / B 2,555 / C 9**
- Divine locks: יהוה 6,828 → LORD(6,514)/GOD(314, pointed-as-Elohim pair class) 上主; אדני 438 → Lord/主; יה 49 → LORD/上主; 0 forbidden strings (耶和華/上帝/祂 absent)

## Exclusions (201 rows, `phase6_excluded_rows.tsv`)
| lexeme | rows | reason |
|---|---|---|
| בַּעַל | 83 | Baal homograph common-noun senses (RCUV verse lacks 巴力) |
| כְּרוּב | 60 | English 'cherubim' = common noun 基路伯 (2 person-Cherub rows kept) |
| אֵפֹד | 48 | ephod garment 以弗得 common noun (keep: Num 34:23 Hanniel son of Ephod, 以弗) |
| מְשׁוּבָה 4, בָּגֹוד 2 | 6 | personifications (personified abstractions, not names) |
| כְּפִירִים, בֶּחֶן, חָצֵר | 3 | common nouns ('villages','watchtower','court') |

## Cohort B fixes applied (verified in RCUV)
lexeme-wide: עִבְרִי → 希伯來人 (35/35). Per-verse: Num 26:17 亞律; Num 26:15 哈基; Num 26:58 瑪利;
Neh 3:15 西羅亞; Ps 53:1 / 88:1 麻哈拉; 1Chr 5:10/19/20, 27:31, Ps 83:6 夏甲人; 2Sam 23:26 帕勒提人;
1Sam 21:9 以拉谷. NT: γέεννα 12 rows → Hell/地獄.

## Tier C confirmation
Batch RCUV-substring verification of all 364 C rows: 355 pass → promoted B (evidence `;phase6-rcuv`).
Remaining C (9 rows / 5 lexemes):
- Pharaoh ×4 / Adam ×2 — RCUV elides (exod 5:5 「他」, Gen 3:20 「那人」); BSB render Pharaoh/Adam — acceptable, left C
- escalated: תָּרְמָה (Tormah TC), פִּלְחָא (TC), גִּבְעָה 1 Sam 10:5

## Escalated to user (decisions pending)
1. γέεννα — applied Hell/地獄 (RCUV 地獄); confirm convention
2. יָרֵב (Hos 5:13, 10:6) — applied 大王 (RCUV main); alternative footnote 耶雷布王
3. Βαριωνᾶς (1 row) — applied 約拿的兒子 (descriptive); alternative transliteration 巴喇約拿
4. גִּבְעָה 1 Sam 10:5 — BSB Gibeah vs RCUV 神的山 (descriptive)
5. תָּרְמָה (Judg 9:31) — EN Torma; no TC evidence in RCUV
6. פִּלְחָא (Neh 10:24) — RCUV 毗利哈 vs BSB-backed Hananiah

## Outputs
- `word_name_map.tsv` (38,299 rows, sorted Book/Chapter/Verse/WordID)
- `name_master.tsv` 3,062 lexemes (reconciles to 38,299), `name_overrides_by_verse.tsv` 1,400 rows
- `phase6_excluded_rows.tsv` (201), `tier_c_review.tsv` (5 lexemes / 9 rows)
