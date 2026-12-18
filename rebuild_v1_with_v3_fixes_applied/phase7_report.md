# Phase 7 — validation & integration dry-run

Script: `rebuild/phase7_validate.py` (assertions), `rebuild/phase7_dryrun.py` (ingestion).
**All machine assertions PASS.**

## Assertion results
| # | check | result |
|---|---|---|
| 1a | (Book,WordID) unique in map (38,299 keys) | PASS |
| 1b | every map (Book,WordID) exists in morphology | PASS |
| 2 | Book keys in 1..66 | PASS |
| 3a | forbidden TC strings (耶和華/上帝/祂/雅威) absent | PASS |
| 3b | no empty EN / TC / NameType | PASS (0) |
| 3c | יהוה 6,828 → LORD (6,514) / GOD (314 Elohim-pointed pair class); TC 上主 everywhere | PASS |
| 3d | אדני 438 → Lord/主 | PASS |
| 3e | יה 49 → LORD/上主 | PASS |
| 3f | NT (Book≥40) rows all `N-*` morphology codes | PASS |
| 3g | none of the 272 flagged wrong-form (EN,TC) pairs remain (D_* heuristic-review category excluded) | PASS |
| 4a | master sum == map rows (38,299) | PASS |
| 4b | map lexemes ⊆ master | PASS |
| 4c | master lexemes ⊆ inventory | PASS |
| 5a | EN convention vs 22/BSB | INFO: 677 lexemes differ (see rationale) |
| 5b | TC convention vs 22/和修 | INFO: **0 diffs** |

## Convention rationale (check 5)
- **TC: zero diffs** — the TC string-set matches the 22-file/和修 conventions exactly.
- **EN: 677 diffs, one rationale class** — the 22 file often keeps Rahlfs' Greek-derived
  transliteration (Αἰθίοψ→'Aithiops', Θυάτειρα→'Thuateira', Κανᾶ→'Kana', Διόσκουροι→'twin');
  the rebuild follows the BSB-first policy to standard BSB/ABT English
  (Ethiopian, Thyatira, Cana, Castor-and-Pollux). Counts by example:
  Αἰθίοψ, Βενιαμίν (Beniamin→Benjamin), Γόμορρα (Gomorra→Gomorrah), Θέσσαλλοννίκη
  (Thessalonike→Thessalonica) spellings, etc.

## Spot audits (check 6; `phase7_audit_samples.tsv` + manual review)
- Gen 1: **0 name rows** (correct — no proper name in Gen 1); Gen 2: 22 rows (Eden 伊甸, rivers 底格里斯/幼發拉底…)
- Gen 10:2/6 (Japheth 雅弗 …; Egypt row 麥西 is RCUV-verified at 10:6), Gen 32:22/28 (Jacob 雅各 ↔ Israel 以色列)
- Num 26 (呂便 genealogy incl. fixed 亞律/哈基), 1 Chr 1:1–2 (亞當/塞特/以挪士/該南…)
- Ps 3:1 title (David 大衛, Absalom 押沙龍, LORD 上主)
- Esther (book 17): Xerxes 亞哈隨魯 ×30; the 17/1/10 'Ahasuerus' row is anchored to the distinct LXX word Ἀσουηρός at that verse (eunuch list)
- Neh 7:61 (特‧米拉 … 基綠 Cherub-as-person kept), Neh 7:6 (尼布甲尼撒/巴比倫/耶路撒冷)
- Matt 1:1 (耶穌基督，大衛，亞伯拉罕), John 21:15–17 zone (西門/約翰/彼得/耶穌 ✓ Simon vs Peter per-verse disambiguation), Rev 7:4–8 (12-tribe sealed list, ordered 猶大…便雅憫 ✓)
- All sampled renderings agree with RCUV/和修 conventions.

## Dry-run ingestion (check 7)
- Throwaway copy of morphology.sqlite → added EnglishName/ChineseName → UPDATE by (Book,WordID)
- 38,299/38,299 rows ingested; PRAGMA integrity_check = ok
- spot Book1 WordID6450 (עברי) = ('Hebrew', '希伯來人') ✓
- **Live DB byte-identical before/after (sha256)** — no live writes

## Final state
`rebuild/word_name_map.tsv` 38,299 rows — A 35,735 / B 2,558 / C 6 (Pharaoh×4 + Adam×2, BSB-anchored, RCUV elides);
EN/TC/NameType complete; divine locks enforced; `name_master.tsv` 3,062 lexemes reconciling exactly;
`name_overrides_by_verse.tsv` 1,400 rows; cumulative `phase6_excluded_rows.tsv` 201 rows.
