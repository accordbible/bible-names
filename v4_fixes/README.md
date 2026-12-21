# v4 Name-Data Fixes (2026-12-21)

**432 cell-level corrections** applied across `rebuild_v1_with_v3_fixes_applied/`, `rebuild_v2_with_v3_fixes_applied/`, `v3_additional_features/`, `word_name_map_master_v3.tsv`, and the newly published **`word_name_map_master_v4.tsv`** (38,537 × 24). Every change is recorded cell-by-cell in [`fixes_log.tsv`](fixes_log.tsv).

## Root Cause

A group of 30 OT lexemes had missing BSB / names-file cells during the original rebuild, causing raw **ETCBC fallback transliterations** (e.g., `Batseba`, `Qadesbarnea`, `Tiglatpileser`, `Kisleyw`, `Beytsemes`, `Qiryatyearim`, `Isboset`, `Benhinom`) to leak into `ABT_EN`, plus **three real `ABT_TC` bugs** and **one `kind` misclassification**.

## Summary of Fixes

### 1. English ETCBC-Fallback Names → Standard English (30 OT lexemes)

| Lexeme | Old `ABT_EN` | New `ABT_EN` | Occurrences |
| :--- | :--- | :--- | ---: |
| `בֵּית שֶׁמֶשׁ` | `Beytsemes` | **`Beth-shemesh`** | 20 |
| `קִרְיַת יְעָרִים` | `Qiryatyearim` | **`Kiriath-jearim`** | 19 |
| `בַּת שֶׁבַע` | `Batseba` | **`Bathsheba`** | 11 |
| `אִישׁ בֹּשֶׁת` | `Isboset` | **`Ish-bosheth`** | 11 |
| `קָדֵשׁ בַּרְנֵעַ` | `Qadesbarnea` | **`Kadesh-barnea`** | 10 |
| `בֵּית שְׁאָן` | `Beytsean` | **`Beth-shean`** | 9 |
| `בֶּן הִנֹּם` | `Benhinom` | **`Ben-hinnom`** | 9 |
| `עֹפֶל` | `Opel` | **`Ophel`** | 8 |
| `מַלְכִּי שׁוּעַ` | `Malkisua` | **`Malchishua`** | 5 |
| `עָכֹור` | `Akor` | **`Achor`** | 5 |
| `רָפָה` / `רָפָא` | `Rapa` | **`Raphah` / `Rapha`** | 9 |
| `קִיר` | `Qira` | **`Kir`** | 4 |
| `שְׁתַר בֹּוזְנַי` | `Setarbozenay` | **`Shethar-bozenai`** | 4 |
| `מְרִיב בַּעַל` | `Meribbaal` | **`Merib-baal`** | 4 |
| `תִּגְלַת פִּלְאֶסֶר` | `Tiglatpileser` | **`Tiglath-pileser`** | 3 |
| `חֲצַר עֵינָן` | `Hatsareynan` | **`Hazar-enan`** | 3 |
| `בַּעַל גָּד` | `Baalgod` | **`Baal-gad`** | 3 |
| `צָרְפַת` | `Tsarepata` | **`Zarephath`** | 3 |
| `אֶבֶן הָעֵזֶר` | `Haebenhaezer` | **`Ebenezer`** | 3 |
| `אֵסַר חַדֹּן` | `Esarhadon` | **`Esarhaddon`** | 3 |
| `כִּסְלֵו` | `Kisleyw` | **`Kislev`** | 2 |
| `צְדָד` | `Tsedada` | **`Zedad`** | 2 |
| `בַּעַל בְּרִית` | `Baalberit` | **`Baal-berith`** | 2 |
| `אִיכָבֹוד` | `Ikabod` | **`Ichabod`** | 2 |
| `צְבֹעִים` | `Tseboim` | **`Zeboim`** | 2 |
| `גִּתַּיִם` | `Gitayema` | **`Gittaim`** | 2 |
| `שֵׁשַׁךְ` | `Sesak` | **`Sheshach`** | 2 |
| `עִמָּנוּ אֵל` | `Imanuel` | **`Immanuel`** | 1 |
| `שְׁאָר יָשׁוּב` | `Searyasub` | **`Shear-jashub`** | 1 |

### 2. Traditional Chinese (`ABT_TC`), `kind`, & Interpunct Fixes

| Lexeme | Column | Old | New | Reason |
| :--- | :--- | :--- | :--- | :--- |
| `קָדֵשׁ בַּרְנֵעַ` | `ABT_TC` | `加低斯` | **`加低斯‧巴尼亞`** | Missing suffix; uses standard `‧` (`U+2027`) |
| `קָדֵשׁ בַּרְנֵעַ` | `kind` | `person` | **`place`** | `BL663` is a toponym, not a person |
| `בֶּן הִנֹּם` | `ABT_TC` | `亞割` | **`欣嫩子`** | Mistranslation (`亞割` is Achor; Ben-hinnom appears at `2 Chr 28:3`, `33:6`) |
| `שֵׁשַׁךְ` | `ABT_TC` | `巴比伦` | **`示沙克`** | Contained Simplified Chinese `伦`; corrected to Traditional Chinese `示沙克` |

### 3. Interpunct Standard

Traditional Chinese compound two-part biblical names use **`‧` (`U+2027`, hyphenation point / 間隔號)** exclusively — never `·` (`U+00B7`) or `・` (`U+30FB`). Single fused CUV names (e.g., `伊施波設`, `亞伯尼歌`, `麥基洗德`, `以便以謝`, `以撒哈頓`, `以馬內利`) remain undotted.
