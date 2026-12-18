# Version 2 — curated NT name-bearing adjectives (plan Q2 deferred follow-up)

Baseline: byte-identical copy of version-1 (`rebuild/`, sha1 629e56a7987c77d68f1cff8460effc8647e3968c).

## What was added
The Q2 decision ("NT group adjectives coded A-*-PG are OUT by default; may revisit") was revisited.
All 8,812 A-* rows / 787 lexemes in NT (Book≥40) were swept; 740 of them are common adjectives
(πᾶς 1,244×, πολύς, ἅγιος, νεκρός…) and stay out. The genuine name-bearing set = 25 lexemes / 251 rows
(`v2_nt_adjective_packet.tsv`, each with RCUV verse samples), hand-verdicted in `v2_nt_adjectives.tsv`:

**Included: 17 lexemes / 238 rows** (EN/TC verified against RCUV verse text; 228 pass-verified,
10 rows where RCUV renders the context differently (拿撒勒的, 猶太的, 猶太地區…) stay C, `v2adj-rcuv-miss` noted):
- person (11): Ἰουδαῖος Jews/猶太人 194, Ῥωμαῖος Romans/羅馬人 12, Ναζαρηνός Nazarene/拿撒勒人 5,
  Αἰγύπτιος Egyptian/埃及人 5, Ἐφέσιος Ephesians/以弗所人 5, Σιδώνιος Sidonian/西頓 2,
  Ἀθηναῖος Athenians/雅典人 2, Χανααναῖος Canaanite/迦南 1, Βεροιαῖος Berean/庇哩亞 1,
  Στωϊκός Stoic/斯多亞 1 (parallel to v1 Ἐπικούρειος 伊壁鳩魯), Ἰταλικός Italian/義大利 1 (義大利營)
- place (6): Ἰτουραΐα Ituraea/以土利亞, Τραχωνῖτις Trachonitis/特拉可尼 (Lk 3:1),
  προβατικός Sheep Gate/羊門 (Jn 5:2), Ἀδραμυττηνός Adramyttium/亞大米田,
  Ἀλεξανδρῖνος Alexandrian/亞歷山大 (ships, Acts 27–28), Γαλατικός Galatian/加拉太 (region)

**Excluded: 8 lexemes / 13 rows** (qualifiers/languages, not names):
ἐθνικός (generic 外邦人), Ἑβραΐς + Ἑλληνικός (language names 希伯來話/希臘話 — NameType person|place cannot host),
Ἰουδαϊκός, Λευϊτικός, θεοστυγής, φιλόθεος, θεόπνευστος.

## Mechanism
- `phase2_inventory.py` (v2 copy): appends included A-* rows to the spine, flag `V2ADJ`
- `phase34_assign.py` (v2 copy): same append inside its internal spine build (it does not read the backbone file)
- `v2_fill_adjectives.py`: fills EN/TC/NameType from the verdict table, RCUV-verified per verse
- `v2_promote_rcuv.py`: tier normalisation (miss rows → C; RCUV-confirmed C rows → B `;phase6-rcuv`)
- user-decision rows from v1 re-applied (提爾瑪 / 毗利哈 / 基比亞-keep)

## Validation (`phase7_validate.py` — 14/14 PASS)
- 38,537 rows = v1 rows (38,299) + 238 adjective rows; `phase7_validate.py` extended to accept
  `A-*` codes for v2adj-tagged NT rows; all other assertions unchanged and passing
- divine locks intact; 0 forbidden TC strings; 0 empty names; reconciliation exact (master sum = 38,537)
- master lexemes 3,079; overrides 1,398
- v1 invariant: every v1 (Book,WordID) row present in v2 with unchanged assignment (only added rows differ)
- dry-run ingestion: 38,537/38,537 into throwaway copy, integrity ok, live DB byte-identical

## Versioning
- v1 (`rebuild/`) stays the canonical deliverable unless you adopt v2;
  adopting v2 = same three files (`word_name_map.tsv`, `name_master.tsv`, `name_overrides_by_verse.tsv`)
  from `rebuild_v2/` + `v2_nt_adjectives.tsv` verdict list.
