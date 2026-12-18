# Name Master Rebuild Plan (word-aligned, morphology-keyed)

Companion to `README.md`, `02_reference_versification_audit.md`, `03_names_22_vs_24_comparison.md` in this directory.
Status: **plan for approval — no execution yet**.

## 0. Goal and deliverables

Rebuild the name mapping completely, word-by-word, keyed to `24_Translation_HebrewOT_GreekNT/morphology.sqlite` so every row can later be integrated into that database verbatim.

**Deliverable 1 — word-level map** `24b_names_master_issues/rebuild/word_name_map.tsv`

```
WordID, ClauseID, Book, Chapter, Verse, Word, Lexeme, MorphologyCode,
EnglishName, ChineseName, NameType, exlbpID, exlblID, Confidence, Evidence, Notes
```
- `WordID … Word` copied verbatim from the morphology table (versification = English keys, `WordID` unique per `(Book, WordID)` — see memory note).
- One row per proper-name word occurrence. Estimated ≈ 33,113 OT `nmpr` + 2,909 NT `N-*-P` + curated additions ≈ **36k rows**.
- `Confidence` ∈ {A, B, C}; Tier C rows are individually reviewed before sign-off (per your requirement to check uncertain rows one-by-one).
- `NameType` ∈ {person, place} per your spec; boundary policy in §3 (needs your confirmation on 4 points).

**Deliverable 2 — lexeme-level master** `24b_names_master_issues/rebuild/name_master.tsv`

```
testament, lexeme, kind, count, EnglishName_default, ChineseName_default,
exlbpIDs, exlblIDs, bsb_votes, esv_majority, status, exception
```
(`exlbpIDs`/`exlblIDs` = pipe-separated ids used by the lexeme's word rows, majority identity first — a lexeme can legitimately hold two identities, e.g. יִשְׂרָאֵל as person-Jacob and place/nation.)
("Like the one in `24_...`" in shape, but rebuilt on the 22 file's evidential design: per-verse overrides live in the word-level map, while the lexeme row carries the default + documented exceptions.)

**Deliverable 3** `rebuild_v1_with_v3_fixes_applied/name_overrides_by_verse.tsv` — any lexeme whose rendering differs from its default in specific verses (the 22 file's `split` mechanism, made explicit) — so nothing is silently collapsed.

**Deliverable 4** `rebuild_v1_with_v3_fixes_applied/REBUILD_REPORT.md` — counts, decision log, Tier C review record, validation results, diff vs both predecessors.

## 1. Ground rules (from the three audits)

1. **Versification target is `morphology.sqlite`** (English verse keys). Everything is first converted to those keys; nothing may reference BHS/MT keys afterwards (`02` §1).
2. **`WordID` is per-book only.** Keys are `(Book, WordID)`; rows are always sorted `Book, Chapter, Verse, WordID`.
3. **Never a verse-scoped vote.** The 24 master's failure mode (`README.md` §3) is banned: a name is assigned to a *word position*, and evidence is consumed at word position. Where position is not directly determinable, we anchor on identity constraints and route leftovers to review — never "the most common name in the verse".
4. **Evidence is tiered and no single source is trusted blindly**, including `Interlinear`/`Translation` (used as hints only, per your remark) and including BSB (it is the *convention* authority, not proof of which word is a name).
5. **The morphology `%-P%` NT filter is banned.** Correct Greek proper-noun code filter: `N-*-{P,PG}` (`02` §2). Every candidate list is cross-checked so that the 8-verb problem and 598-junk-lexeme problem cannot recur: a word is a candidate only if it appears in morphology with a name code **and** survives the plausibility checks of Phase 2.
6. **No artifacts propagate**: doubled tokens, `LOR D`-type splits, blank rendering cells are repaired at ingest (`02` §3–4), and the output asserts clean (§6).

## 2. Inputs and reliability ratings

| Input | Role | Reliability | Notes |
|---|---|---|---|
| `24_.../morphology.sqlite` | **spine**: words, verses, codes; `Translation`/`Interlinear` as hints | spine exact; hints ~72% string-helpful, wrong in a minority | keys of both deliverables |
| `24_.../names_references/names_english_chinese_names_latest.tsv` | per-name-occurrence cross-version tokenization (EN + TC + exlb_id) | tokenization good where positioned; **BHS/MT verse keys** (convert); 292 blank-ABT rows; 290 doubled-token rows; scope gaps (Joshua −144, Ezekiel −221) | primary cross-version evidence after cleanup |
| `22_.../names.tsv` (93.8% GT-correct) | curated lexeme list, kinds, defaults, evidence, exceptions | English defaults high-quality; **no Chinese** | candidate lexeme authority + default spelling when word-position evidence is unavailable |
| `22_.../principles.md` | decision rules (LORD/Lord/Lord GOD, Ἰησοῦς=Jesus w/ Joshua verses, Ἰούδας splits) | normative | encoded as explicit rules in Phase 3 |
| BSB.bible (both 22_ and 24_ dirs) | spelling convention authority; direct-text verification | text exact, mapping is what we solve | used via the reference file + spot grep |
| `morphology_*` hints (`tagged_translations.sqlite`, `tagged_translations_custom.sqlite`, `biblemate/data{,_custom}/clauses`) | secondary word-level evidence (per-word BSB/ABT/TC of clauses/words) | good but not proven; used as *supporting* votes only | cross-check layer in Phase 3/4; anything they contradict goes one tier down |
| Old names_master (24) | negative examples + TC column harvest | 71.1% EN; TC 99.4% string-match to 和合本/修訂版 conventions | TC seed only; its 47 以色列-contaminated rows are re-derived, not reused |
| `~/biblemate/data/indexes2.sqlite` (`exlbp*` persons 21,022 entries, `exlbl*` places 4,430, each with `_sc`/`_tc` Chinese twins; 60,634 labeled refs / 22,189 verses) | **provenance + identity keys**: the source of the reference file's `exlb_id`/`exlb` columns and of its per-id labels; verified: 2,626/3,000 sampled rows' TC cell == index2 per-id TC label | verse-level only (BHS keys — convert; ' ... '-separated multiple refs per verse); labels are Marvel conventions, not BSB (user-flagged); includes concept refs (BP7000 'God/Lord/Father', BP7400 'Holy Spirit') that are NOT word-level names; **its TC labels are FORBIDDEN for divine lexemes** (labels are 上帝\|耶和華; project rule = 上主/主/神) | roles: (a) `NameType` anchor — `exlbp`=person, `exlbl`=place; (b) per-id EN+TC label dictionaries as evidence; (c) identity anchoring in the within-verse assignment (each ref row carries an id); (d) reconciliation target in Phase 0 — the 36,898 reference rows must map cleanly onto the 60,634 index refs |

## 3. Classification boundaries — defaults proposed (need your OK on 4 points)

The word-level map resolves *each occurrence*; a lexeme's default type comes from majority of its occurrences. Proposed defaults:

| Question | Default proposal |
|---|---|
| **Q1. Divine names** (יהוה, אלהים-as-title, אדני, יה, κύριος-for-God, θεός…) — `person` or excluded? | **ACCEPTED (2026-12-17): include as `person`; renderings LOCKED to `24_.../plan.md:30-35` (Option A) + `glossary.tsv`: יְהוָה→LORD/上主 (never Yahweh/Jehovah/耶和華), אֲדֹנָי→Lord/主 with the `Lord GOD`/`主上主` pair rule word-level, שַׁדַּי→Almighty, יָה→LORD. A **glossary-override layer sits above BSB/和合本/修訂版 evidence** (Phase 3/4 correction of the original 修訂版-cell-first default). Glossary-covered common-noun divine words (אֱלֹהִים, θεός, κύριος, אָדוֹן, שָׁמַיִם, אֶרֶץ, חֶסֶד…) stay OUT of the map. χριστός rides in as normal `N-*-P` row (Christ/基督). Borderline for Phase 6: יְהוָה צְבָאוֹת (Hosts/萬軍). 22-file per-verse exceptions for אֲדֹנָי (Josh 7:8, 1 Kgs 3:10/15, 8:53, Ezra 10:3, Neh 1:11, 4:14) become `name_overrides_by_verse.tsv` rows. |
| **Q2. Gentilic/tribal nouns** (Ammonites, Jews, Israelites, Hittites…) and group adjectives (Ἰουδαῖος) | **ACCEPTED (2026-12-17): include, `person` (peoples = persons collectively) — OT as spine `nmpr` tags provide them; NT as `N-*-P` nouns (incl. the 4 extras: Ἰσραηλίτης, Λευΐτης, Νεφθαλείμ, Ἑβραῖος-sense). NT group *adjectives* (Ἰουδαῖος 194×, Ἑλληνιστής, etc., coded `A-*-PG`) are OUT of the map by default. ⚠ Deferred follow-up: after the name mapping is finalized, we may revisit NT adjectives and add a curated subset (e.g. "the Jews/Ἰουδαῖος") if translation consistency demands it — mechanism: the same word-map can be extended rows only, no schema change; decision recorded here so it isn't forgotten. |
| **Q3. Titles** (Christ/Messiah, Baptist, Nazarene, Zealot, Hosts/σεβαώθ, Abaddon, Geenna) — 22's `title` kind (37 rows) | **ACCEPTED (2026-12-17): include** — `person` for beings/epithets-of-person (Christ, Baptist, Zealot, Abaddon), `place` for Geenna; clearly common-noun senses (θάλασσα "sea", σάββατον) stay out. **Plus: every word row carries `exlbpID`/`exlblID`** (indexes2 identity; normally exactly one filled, matching `NameType`; both empty when the occurrence has no index ref or is Tier-C unresolved; candidate conflict person-vs-place → Tier C). |
| **Q4. Multi-sense lexemes** (יִשְׂרָאֵל = Jacob(person)/nation(person-collective?)/land(place); שֵׁם place/person; כַּשְׂדִּים place/people) — `NameType` must be per occurrence | **ACCEPTED (2026-12-17): per-occurrence resolution** — (1) structural context cues (construct chains: "land of", "sons of", "hill of", בֵּית/הַר/עִיר compounds); (2) anchored `exlbpID`/`exlblID` identity from index2 when it separates the senses; (3) else lexeme-dominant sense, flagged Tier B. **Quality rule (user-confirmed): every uncertain or low-confidence row is checked one-by-one** — Phase 6 review scope is therefore not only leftover Tier C words but *all* conflicting/empty/ambiguous cases: id-label vs row-cell disagreement, cue conflicts, sense-undecidable verses, provisional-status lexemes. Exit criterion unchanged: no undecided rows remain. |

## 4. Pipeline

### Phase 0 — Build directory + cleanup pass
- New subfolder `24b_names_master_issues/rebuild/` (scripts immutable + logs, deliverables written there; repo-relative paths only).
- Reference-file cleanup: strip doubled tokens to single (290 rows), fix `LOR D`/`LORD s land`/case slivers, re-run blank-cell inventory (292 all-blank rows are kept as *unanchorable* → resolved in Phase 3 by other sources).
- **index2 reconciliation**: parse `exlbp*/exlbl*` refs per verse into an ordered per-verse ref list (`id`, EN label, TC label); reconcile with the reference file rows (36,898 rows vs 60,634 refs — identify dropped concept-refs and duplicates; every kept reference row must own exactly one index ref id). Output: per-verse ordered id anchors used throughout Phase 3.

#
> **PROGRESS (2026-12-17):** Phase 0 done (reference_cleaned.tsv, index2_refs_per_verse.tsv). Phase 1 done — verse_key_map.tsv (16,342 rows, 0 unmapped; 15,583 identity / 744 content-shift / 15 BHS-only 'shift-kept'), method = whole-book IDF-weighted content-DP (`rebuild_v1_with_v3_fixes_applied/phase1c_content_align.py`, report `rebuild_v1_with_v3_fixes_applied/phase1c_report.md`); Psalms title-merge rule and 1-Chr-6 genealogy offset verified against label sets. Phase 2 done — name_word_spine.tsv (38,500 words: OT 33,795 = 33,113 nmpr + 682 curated-additions; NT 4,705 = N-*-P|L|T; A-*PG/LG adjectives excluded per Q2), inventory_lexemes.tsv (3,067 lexemes; all covered by the 22-file except the 4 predicted NT extras), ref-row pairing 97.9% (`rebuild_v1_with_v3_fixes_applied/phase2_inventory.py`, `rebuild_v1_with_v3_fixes_applied/phase2_report.md`). Phase 3+4 done (`rebuild_v1_with_v3_fixes_applied/phase34_assign.py` → `rebuild_v1_with_v3_fixes_applied/word_name_map.tsv`, 38,500 rows; EN-empty 0, TC-empty 239, NameType-empty 0; confidence A=35,746 / B=1,835 / C=919). Assignment chain: divine glossary > paired ref row (BSB token + row RCUV2011t/和合本t) > 22-lexeme default > BSB rendering; TC fallback chain adds lexeme-TC-seed, per-verse index2 refs (BHS coords, `index2_refs_per_verse.tsv`), and normalized-label index2 identity (Kirjath/Kiriath alias map) with the matched BL/BP id written into exlbpID/exlblID. **PAUSED at the agreed post-Phase-3 checkpoint — Tier C = 919 rows (`rebuild_v1_with_v3_fixes_applied/tier_c_review.tsv`): 682 curated-addition words (22-file provisional/known-rendering) + 237 TC-empty / forbidden-TC-cleared (118+ lexemes: index2-absent hapaxes like Obed-Edom/Abed-nego + 22-file `provisional` NT like γέεννα/Γαλιλαῖος left unseeded on purpose). Awaiting user review before Phase 5 (aggregation) — Phase 6 will review all 914 rows one-by-one.**
>
> **PROGRESS 2 (2026-12-17):** User confirmed: Phase 6 covers all 919 Tier C rows; Jah יָהּ = LORD/上主 (now Tier A, 49 rows). Fixes driven by Phase 5 reconciliation: niqqud-strip collision in the 22-lexeme dict (Solomon/Salma both → "שלמה") fixed with a collision-aware lookup; bare function-word tokens ("of Solomon"/"To Timothy" cell splits) demoted from EN assignment (0 function-word EN rows remain; the 5 "On" rows are the legitimate city אוֹן). **Phase 5 done** (`rebuild_v1_with_v3_fixes_applied/phase5_aggregate.py` → `rebuild_v1_with_v3_fixes_applied/name_master.tsv` 3,067 lexemes, `rebuild_v1_with_v3_fixes_applied/name_overrides_by_verse.tsv` 1,409 rows; sum(count)=38,500 reconciliation gate passed; report `rebuild_v1_with_v3_fixes_applied/phase5_report.md`). Tier C now 917 (`rebuild_v1_with_v3_fixes_applied/tier_c_review.tsv`: 682 curated additions + 235 TC-empty). **Next: Phase 6 one-by-one review of all 917 rows + the 1,306 token-anchored override spot-check, then Phase 7 validation.**

## Phase 1 — Verse-key conversion (BHS/MT → English)
Two independent mapping constructions, reconciled:
1. **Rule-based map** for the documented BHS splits (Gen 32:33→32:32; Exod 7:26–27→8:1–2; Lev 5:20–26→6:1–7; Deut 28:69→29:1; Num BHS-17→16:36+; 1Sam 5:21–26→6:1–6; 1Kgs/2Kgs/1Chr/2Chr/1Chr-5 superscription offsets; Psalm title-length offsets per chapter; Joel 2:28–32↔3:1–5; Jonah 2:1; Micah?; Nahum 1:15↔2:1; Mal 3:24↔4:1; Romans 16 doxology).
2. **Monotonic sequence alignment** (Needleman–Wunsch per book over the verse lists, similarity = per-verse token-count/nmpr-count match) — this independently discovers every split without lists, and flags any rule-map that disagrees.
- Output: `rebuild_v1_with_v3_fixes_applied/verse_key_map.tsv` (BHS key → English key, with rule-id). **Every reference row lands on an existing morphology verse key; zero null-mapped tokens is the gate** to Phase 2.

### Phase 2 — Candidate word inventory (the spine decides)
- OT: `MorphologyCode LIKE '%nmpr%'` (33,113 words). NT: `LIKE 'N-%-P%'` or `'N-%-PG%'` (2,909 words / 325 lexemes).
- **Curate with the 22 file**: (a) add 22's lexemes/kinds not covered by codes (82 lexemes: titles, Σιών-type, Kidron, ζηλωτής…) with words located by morphology lookup (their Greek/Hebrew words exist in morphology under other codes — located, tagged, counted); (b) mark morphology `nmpr` lexemes that are *not* names (the 5 empty/odd cases like קֹהֶלֶת-as-tag, קָדוֹשׁ) using the 22 file + a manual pass over the ≤30 most suspicious tags;
- Deliverable: `rebuild_v1_with_v3_fixes_applied/name_words_inventory.tsv` with per-lexeme: code source, kind→NameType default, count — count must reconcile exactly with the spine before Phase 3.

### Phase 3 — Word-aligned resolution (English)
For each aligned verse, we have the reference token list (ordered, cleaned) and the spine's name-word list (ordered by `(Book, WordID)`):
1. **Positional zip** where counts match (≈12,260 verses expected) → word-level pair, Confidence B (A when 22 default and morphology `Translation` also agree).
2. **Identity-anchored assignment** where counts mismatch (≈4,000 verses): each ref token now carries an `exlb_id` (from the index2 reconciliation) — a *name identity* with `NameType` already implied (`exlbp`→person, `exlbl`→place) and per-id EN/TC labels. Each spine word has a candidate rendering set from its lexeme (22 default, morphology `Translation`, prior name_master, index2 label). Solve the per-verse bipartite/greedy assignment: anchor exact spelling matches first, then identity-plausible matches, then positional, then lexical-knowledge. The id also supplies `NameType` and a second Chinese label; disagreements between the id-label and the row's TC cell downgrade one tier. Leftover words/tokens → Tier C.
3. **Rules from principles.md applied explicitly**: יהוה→LORD (divine, A-confidence), אֲדֹנָי→Lord and Lord-GOD pairing when the next word is יהוה, יה/ye→LORD, Ἰησοῦς→Jesus with Joshua in the BSB-Joshua verses, Ἰούδας per-verse split, etc. **Plus the Q1 glossary-override layer (accepted 2026-12-17): `glossary.tsv` renderings are authoritative before any BSB/和合本/修訂版/`Translation` evidence; divine-name TC uses 上主/主/神, never 耶和華/上帝/祂.**
4. **Supporting votes** (`tagged_translations*`, clauses) consulted for Tier B/C rows only — they can *downgrade* or *confirm*, they cannot override the word-position evidence (ground rule 4).
- Output: partial `word_name_map.tsv` (EN side) with Confidence and Evidence per row.

### Phase 4 — Word-aligned resolution (Chinese)
Same word positions; Chinese name strings taken from the reference file's `rcuv2011t → cu1995t` cells of the *same occurrence row* (the file's tokenization is per source-occurrence, so its TC rides along the EN alignment). Cross-checks: (a) the master's TC string-set should match 和修本 conventions (the earlier 1,362/1,370 finding); (b) `tagged_translations_custom.sqlite` TC column votes at Tier B/C. Output TC per word; base 和合本, taking 和合本修訂版 readings only where the revision differs (implemented as the `rcuv2011t → cu1995t` cell order; name renderings differ between the two versions only in the small documented set), plus the 8 known ‧-style and 19 CU-deviation names documented as intentional.

### Phase 5 — Aggregation to lexeme master
- Roll up the word map per lexeme: default EN/TC (majority, BSB-conventional tie-break), `kind`, `count` (must equal spine count exactly), `bsb_votes`, `esv_majority` (recomputed from evidence rows), `status` (bsb/split/glossary/provisional in 22's scheme), `exception` (auto-written for splits, unanchorable verses, divine-name rule).
- Per-verse deviations → `name_overrides_by_verse.tsv`.

### Phase 6 — one-by-one review of every uncertain / low-confidence row
- Scope (user-confirmed 2026-12-17): **not only leftover Tier C words** — every row without unanimous, independent evidence goes under individual review: conflicting evidence (id-label vs row-cell vs `Translation`), sense-undecidable multi-sense verses, blank-cell rows, provisional-status lexemes, quirky title kinds (cf. the Ἀσιάρχης/'Asia' class), and any row I would otherwise auto-decide with a shaky basis.
- Mechanism: `rebuild_v1_with_v3_fixes_applied/tier_c_review.tsv` lists all such rows with the full evidence side-by-side; each row gets a written verdict with sources; still-ambiguous rows go into a short list for your call. Exit criterion: **no undecided rows remain in the deliverables** (they are either upgraded to A/B with recorded evidence or resolved by decision).

### Phase 7 — Validation & integration dry-run
Machine assertions (all must pass; violations block sign-off):
1. Row count & keys: every `(Book, WordID)` exists in morphology; zero duplicates.
2. Versification: 100% of keys are morphology keys (BHS keys impossible by construction).
3. Names sanity: `יְהוָה`→LORD/上主 everywhere (never Yahweh/Jehovah/耶和華/上帝); no doubled tokens; no empty names; no name appears in the audit's 272-flagged wrong forms; NT rows contain zero non-`N-…P` code words.
4. Reconciliation: for every lexeme, word-map rows == morphology count; master `count` == same; master rows ⊆ inventory.
5. Convention: EN string-set vs BSB names (report diffs); TC string-set vs 和合本/修訂版 conventions (report diffs, each diff carries a written rationale).
6. Spot audits: hand-checked sample = Gen 1–2, Gen 10, Gen 32, 1 Chr 1–9 (the 24 file's worst area), Ps 3 (titles), Esth 1 (Xerxes), Neh 7, Rom 7, Rev 7 (tribe list), the 10 worst former-garbage verses.
7. Dry-run ingestion: load the map into a throwaway copy of morphology as `EnglishName`/`ChineseName` columns and byte-verify (no live DB writes without your OK), per the VACUUM/byte-verify habit.

## 5. Estimated review load & accuracy targets

| Tier | Share of ~36k words | Fate |
|---|---|---|
| A (unanimous evidence) | ~55% | done automatically |
| B (positioned, one source silent/variant) | ~40% | done automatically, logged |
| C (unanchored/contested) | maybe 1–3% (300–1,000 words, mostly 1-Chr genealogy + BHS-split verses) | resolved individually in Phase 6 |

Expected end-state: **word map 100% decided, master ≈3,000–3,100 lexemes, every row traceable to evidence.**

## 6. What I would add to your spec (and why)

1. `name_overrides_by_verse.tsv` (deliverable 3) — the 22 file's biggest strength is per-verse disambiguation (Judas/Judah/Jude); a single default column cannot carry it.
2. `Confidence` + `Evidence` columns in the word map — this is what turns "perfect" from a claim into a checkable property.
3. `kind` in the master (superset of person/place) — person/place only cannot express *why* a row exists (title vs gentilic vs place); we keep `NameType` exactly as you specified, and carry nuance in `kind`/`Notes`.
4. A **monotonic-alignment verse map** rather than only a hand list — self-verifying, catches the 34 unmap-able keys from the earlier audit automatically.
5. TC resolved at **word level too** — the 24 master's TC is lexeme-voted and silently wrong in ~47 rows; word-level TC inherits the EN anchors nearly free.

## 7. Risks

| Risk | Mitigation |
|---|---|
| Reference tokenization gaps (Joshua −144 etc.) | spine words get names from 22 defaults + morphology hints; gaps surface as Tier B, never as invented names |
| Reference `exlb_id` provenance | never trusted; only its per-position cross-version tokens are used, and each verse alignment is validated against counts |
| Morphology mis-tags (names tagged non-name) | catch via 22 file + ref-file coverage diff in Phase 2; curated additions are explicit rows |
| `Translation`/`Interlinear` errors | hints only (your rule); never a sole basis; conflicts → Tier C |
| Chinese 和修本 word alignment | TC rides the EN token row of the same occurrence; cross-checked word-wise, not verse-voted |

## 8. Execution order & gating

Phase 0–1 → 2 → 3 → 4 → 5 run first as automation; **pause after Phase 2** (show you inventory + any NameType-boundary effects of §3 defaults) and **pause after Phase 3** (show Tier C list size before we burn review effort on it). Phase 6–7 complete the build. All scripts live in `rebuild_v1_with_v3_fixes_applied/` with logs, re-runnable end-to-end.

> **PROGRESS 3 (2026-12-17): Phase 6 done.** Cohort A (TC-empty Tier C, ~120 lexemes) hand-reviewed one-by-one against RCUV verse text — verdicts in `rebuild_v1_with_v3_fixes_applied/phase6_tc_verdicts.tsv`, e.g. Rehoboth-ir→利河伯, Ben-oni→便‧俄尼, Obed-edom→俄別‧以東, Tiglath→提革拉‧毗列色, γέεννα→Hell/地獄, Ἄππιος→亞比烏市, ἄψινθος→苦艾 (per RCUV, not 茵陳); personifications מְשׁוּבָה/בָּגֹוד and common nouns אֵפֹד/כְּפִירִים/בֶּחֶן/חָצֵר excluded. Cohort B (curated additions) verified against RCUV: 115 TC mismatches found → fixes in `rebuild_v1_with_v3_fixes_applied/phase6_curated_fixes.tsv` (lexeme-wide עִבְרִי→希伯來人 35/35; per-verse genealogy fixes 亞律/哈基/瑪利/西羅亞/麻哈拉/夏甲人/帕勒提人/以拉谷; lexeme-wide אֵפֹד exclude with keep of Num 34:23 person 'Hanniel son of Ephod'). Baal homograph class resolved: 83 common-noun senses excluded, 65 name senses kept (RCUV 巴力/諸巴力 check). Final rebuild state via `rebuild_v1_with_v3_fixes_applied/phase34_assign.py` + single `rebuild_v1_with_v3_fixes_applied/phase6_apply.py` pass from pristine: **`rebuild_v1_with_v3_fixes_applied/word_name_map.tsv` 38,299 rows (38,500 − 201 exclusions), A=35,735 / B=2,555 / C=9, EN-empty 0, TC-empty 2 (escalated), 0 forbidden TC strings; divine locks intact (יהוה 6,828 LORD/GOD-pairs 上主, אדני 438 Lord/主, יה 49 LORD/上主)**. Remaining C = 9 rows: Pharaoh×4 + Adam×2 (RCUV elides, BSB-anchored, acceptable) + 3 escalated. 355 C rows promoted to B on RCUV substring evidence. `rebuild_v1_with_v3_fixes_applied/name_master.tsv` re-aggregated (3,062 lexemes, reconciles 38,299), `rebuild_v1_with_v3_fixes_applied/name_overrides_by_verse.tsv` 1,400 rows, `rebuild_v1_with_v3_fixes_applied/tier_c_review.tsv` refreshed. Report: `rebuild_v1_with_v3_fixes_applied/phase6_report.md`. **Six escalations awaiting user decision** (γέεννα 地獄; יָרֵב 大王 vs 耶雷布王 footnote; Βαριωνᾶς 約拿的兒子 vs transliteration; גִּבְעָה 1Sam10:5 Gibeah vs 神的山; תָּרְמָה TC; פִּלְחָא TC). **Next: Phase 7 validation + spot audit, pending user OK on escalations.**

> **PROGRESS 4 (2026-12-17): Phase 7 done — rebuild complete, all assertions PASS.** User decided the 4 open escalations: תָּרְמָה → 提爾瑪 (invented LXX-only transliteration), פִּלְחָא → 毗利哈 (RCUV; EN Pelahiah), יָרֵב keep 大王, גִּבְעָה 1Sam10:5 keep 基比亞; TC-empty is now 0 and the only C rows left are Pharaoh×4 + Adam×2 (RCUV elides 「他」「那人」; BSB-anchored — acceptable). **Validation (`rebuild_v1_with_v3_fixes_applied/phase7_validate.py`): 14/14 PASS** — unique (Book,WordID) keys all present in morphology; divine locks (יהוה 6,828 LORD/GOD-pairs 上主, אדני 438 Lord/主, יה 49 LORD/上主); 0 forbidden TC strings; 0 empty names; NT rows all N-* codes; 0 flagged wrong-form pairs remain; reconciliation exact (master sum = map rows = 38,299); **TC convention vs 22/和修 = 0 diffs across all 3,062 lexemes**; EN convention diffs (677) = one intentional class (BSB-first English vs Rahlfs transliterations, documented). Spot audits clean: Gen 1 has 0 name rows (by construction), Gen 2 rivers, Gen 10 麥西 (RCUV-verified), Gen 32 Jacob↔Israel, 1Chr 1 genealogy, Ps 3 title, Esther Xerxes 亞哈隨魯 (+1 evidence-anchored Ahasuerus from Ἀσουηρός), Neh 7, Matt 1:1, John 21 Simon/Peter per-verse, Rev 7 full 12-tribe list. **Dry-run ingestion (`rebuild_v1_with_v3_fixes_applied/phase7_dryrun.py`): 38,299/38,299 into a throwaway copy of morphology, integrity ok, live DB byte-identical (sha256-verified, no live writes)**. Deliverables: `rebuild_v1_with_v3_fixes_applied/word_name_map.tsv` (38,299 rows), `rebuild_v1_with_v3_fixes_applied/name_master.tsv` (3,062 lexemes), `rebuild_v1_with_v3_fixes_applied/name_overrides_by_verse.tsv` (1,400), `rebuild_v1_with_v3_fixes_applied/phase6_excluded_rows.tsv` (201), reports `rebuild_v1_with_v3_fixes_applied/phase6_report.md` + `rebuild_v1_with_v3_fixes_applied/phase7_report.md`. **Remaining optional work (user call): live ingestion into the production DB(s) or ABT Bible regeneration — needs explicit user approval per the no-live-write rule; also the 103 non-token overrides spot-check can be tightened on request.**
