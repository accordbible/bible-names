# v5 Name-Data Fixes — NT Raw-Greek Fallbacks & TC Corrections (2026-12-21)

**557 cell-level corrections** across `22` NT lexemes, applied to `rebuild_v1_with_v3_fixes_applied/`, `rebuild_v2_with_v3_fixes_applied/`, `v3_additional_features/`, `word_name_map_master_v3.tsv`, `word_name_map_master_v4.tsv`, and the newly published **`word_name_map_master_v5.tsv`** (`38,537 × 24`). Also synced to `LXX-Rahlfs-1935/24b_names_master_issues/rebuild_v2/`.

Every cell change is recorded in [`fixes_log.tsv`](fixes_log.tsv).

## Summary of Fixes (22 NT Lexemes)

| Greek Lexeme | Old `ABT_EN` | New `ABT_EN` | Old `ABT_TC` | New `ABT_TC` | Count |
| :--- | :--- | :--- | :--- | :--- | ---: |
| `ἐλαιών` | `Elaion` | **`Olives`** | `橄欖山` | *(unchanged)* | 12 |
| `Γαλιλαῖος` | `Galilaios` | **`Galilean`** | `加利利人` | *(unchanged)* | 11 |
| `ζηλωτής` | `Zelotes` | **`Zealot`** | `西門` | **`奮銳黨`** | 8 |
| `Στέφανος` | `Stephanos` | **`Stephen`** | `司提反` | *(unchanged)* | 6 |
| `Ἄρειος Πάγος` | `Areiospagos` | **`Areopagus`** | `亞略巴古` | *(unchanged)* | 4 |
| `Ἰωσῆς` | `Ioses` | **`Joses`** | `約西` | *(unchanged)* | 3 |
| `Ἑλληνιστής` | `Grecian` | **`Hellenists`** | `說希臘話的猶太` | **`說希臘話的猶太人`** | 3 |
| `Πισιδία` | `Pisidian` | **`Pisidia`** | `彼西底` | *(unchanged)* | 2 |
| `Σαμαρεῖτις` | `Samareitis` | **`Samaritan`** | `撒馬利亞女人` | **`撒瑪利亞女人`** | 2 |
| `Σμύρνα` | `Smurna` | **`Smyrna`** | `士每拿` | *(unchanged)* | 2 |
| `θάλασσα` | `Thalassa` | **`Red Sea`** | `紅海` | *(unchanged)* | 2 |
| `Βαριησοῦς` | `Bariesous` | **`Bar-Jesus`** | `巴耶穌` | *(unchanged)* | 1 |
| `Βαριωνᾶς` | `Barionas` | **`Bar-Jonah`** | `約拿的兒子` | *(unchanged)* | 1 |
| `Βλάστος` | `Blastos` | **`Blastus`** | `推羅` | **`伯拉士都`** | 1 |
| `Γαδαρηνός` | `Gadarenos` | **`Gadarene`** | `加大拉` | *(unchanged)* | 1 |
| `Κλήμης` | `Klemes` | **`Clement`** | `革利免` | *(unchanged)* | 1 |
| `Μύρα` | `Mura` | **`Myra`** | `每拉` | *(unchanged)* | 1 |
| `Στάχυς` | `Stachus` | **`Stachys`** | `士大古` | *(unchanged)* | 1 |
| `Ταβέρναι` | `Tabernai` | **`Taverns`** | `三館` | *(unchanged)* | 1 |
| `ἄψινθος` | `Apsinthos` | **`Wormwood`** | `苦艾` | *(unchanged)* | 1 |
| `Ἄππιος` | `Appios` | **`Appius`** | `亞比烏市` | *(unchanged)* | 1 |
| `Ῥεβέκκα` | `Rebekka` | **`Rebekah`** | `利百加` | *(unchanged)* | 1 |

## High-Impact Corrections Caught Before NT Translation
- **`Βλάστος`** (`Acts 12:20`): was `Blastos / 推羅` (Tyre!) → **`Blastus / 伯拉士都`**.
- **`ζηλωτής`**: was `Zelotes / 西門` (Simon!) → **`Zealot / 奮銳黨`**.
- **`Σαμαρεῖτις`**: was `Samareitis / 撒馬利亞女人` → **`Samaritan / 撒瑪利亞女人`**.
- **`Ἑλληνιστής`**: was `Grecian / 說希臘話的猶太` → **`Hellenists / 說希臘話的猶太人`**.
