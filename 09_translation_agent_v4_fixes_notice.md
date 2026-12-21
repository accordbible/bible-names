# Notice to the translation agent — v4 name-data fixes (2026-12-21)

**Repository: `~/dev/bible-names`** (all paths below are relative to this root).

Following the v3 fixes ([`08_translation_agent_v3_fixes_notice.md`](08_translation_agent_v3_fixes_notice.md)), **v4 fixes** resolve **30 OT ETCBC-fallback English spellings**, **3 Traditional Chinese errors**, and **1 `kind` misclassification** (432 cell edits total). See [`v4_fixes/fixes_log.tsv`](v4_fixes/fixes_log.tsv) and [`v4_fixes/README.md`](v4_fixes/README.md) for the complete table and provenance.

## 0. Authoritative files for v4

1. **`word_name_map_master_v4.tsv`** (repo root, 38,537 × 24) — recommended single-file deliverable with all v3 features + v4 fixes applied. *(Also mirrored in `word_name_map_master_v3.tsv` for backward compatibility.)*
2. `rebuild_v2_with_v3_fixes_applied/word_name_map.tsv` (38,537 rows), `name_master.tsv` (3,079 rows), `name_overrides_by_verse.tsv` (1,423 rows) — updated in place.
3. `rebuild_v1_with_v3_fixes_applied/` — kept in sync with v4 fixes.
4. `v3_additional_features/*.tsv` — synced to v4 `ABT_EN`, `ABT_TC`, and `kind`.

## 1. Key actions for translations already produced

- **English (`ABT`)**: Replace any leftover ETCBC fallback spellings (`Batseba` → `Bathsheba`, `Qadesbarnea` → `Kadesh-barnea`, `Tiglatpileser` → `Tiglath-pileser`, `Kisleyw` → `Kislev`, `Beytsemes` → `Beth-shemesh`, `Qiryatyearim` → `Kiriath-jearim`, `Isboset` → `Ish-bosheth`, `Benhinom` → `Ben-hinnom`, etc. — full list in [`v4_fixes/README.md`](v4_fixes/README.md)).
- **Traditional Chinese (`ABT-TC`)**:
  - **`2 Chr 28:3` and `2 Chr 33:6`**: verify `亞割谷` → **`欣嫩子谷`** (Valley of Ben-hinnom, not Achor).
  - **`Kadesh-barnea` verses** (`Num 32:8`, `34:4`; `Deut 1:2, 19`, `2:14`, `9:23`; `Josh 10:41`, `14:6, 7`, `15:3`): verify **`加低斯‧巴尼亞`** (with `‧`, `U+2027`).
  - **`שֵׁשַׁךְ` (Jer 25:26; 51:41)**: **`示沙克`** (Traditional Chinese, not Simplified `巴比伦`).
  - **Interpunct standard**: always use **`‧` (`U+2027`)** for compound two-part names; normalize any stray `·` (`U+00B7`) or `・` (`U+30FB`).
- **Status in `LXX-Rahlfs-1935` (`ABT` & `ABT-TC`, books 1–20)**: already propagated, rebuilt, and passing `audit_study_notes.py` with **0 errors**.
