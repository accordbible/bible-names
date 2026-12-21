# Notice to the translation agent — v5 NT name-data fixes (2026-12-21)

**Repository: `~/dev/bible-names`** (all paths below are relative to this root).

Following v3 ([`08_translation_agent_v3_fixes_notice.md`](08_translation_agent_v3_fixes_notice.md)) and v4 ([`09_translation_agent_v4_fixes_notice.md`](09_translation_agent_v4_fixes_notice.md)), **v5 fixes** clean up **22 NT lexemes** (`557` cell edits total) that carried raw-Greek fallback spellings (`Stephanos`, `Galilaios`, `Smurna`, `Klemes`, `Mura`, `Bariesous`, `Barionas`, `Apsinthos`, `Rebekka`, etc.) or TC errors (`Βλάστος` `推羅` → **`伯拉士都`**, `ζηλωτής` `西門` → **`奮銳黨`**, `Σαμαρεῖτις` `撒馬利亞女人` → **`撒瑪利亞女人`**, `Ἑλληνιστής` → **`說希臘話的猶太人`**).

## Authoritative File for v5

1. **`word_name_map_master_v5.tsv`** (`38,537 × 24`, repo root) — recommended single-file deliverable for ALL future OT & NT translation pipelines (`ABT`, `ABT-TC`, `ABT-P`, `ABT-P-TC`).
2. Full table: [`v5_fixes/README.md`](v5_fixes/README.md) · cell-by-cell audit log: [`v5_fixes/fixes_log.tsv`](v5_fixes/fixes_log.tsv).
3. Also synced in `rebuild_v2_with_v3_fixes_applied/`, `rebuild_v1_with_v3_fixes_applied/`, `v3_additional_features/`, `word_name_map_master_v4.tsv`, `word_name_map_master_v3.tsv`, and `LXX-Rahlfs-1935/24b_names_master_issues/rebuild_v2/`.
