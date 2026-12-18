# Phase 3+4 report — word-level name assignment

Script: `rebuild/phase34_assign.py` → `rebuild/word_name_map.tsv` (38,500 rows, spine-identical keys).

## Method

Per verse: greedy monotonic pairing of reference tokens (split on `[,\s]+`) against the
verse's spine words (ordered WordID), window ≤6, with a 0.2 boost when the attached
exlb id's index2 label also matches the word rendering. Leftover ref tokens are
reported (`leftover_ref_tokens.tsv`, 1,104 — mostly tokens whose spine word already
paired with a different ref row, e.g. multi-token rows "Mighty One of Jacob").

## Assignment chains

English (per word):
1. Divine glossary (24 glossary.tsv), incl. the "Lord GOD"/GOD pair rule.
2. Paired ref row's BSB token.
3. 22-file lexeme default (Rahlfs-style spellings, e.g. Batseba/Beytsemes).
4. BSB rendering (Translation column) — hint-only fallback.

Chinese (per word):
1. Divine glossary TC lock (יהוה→上主, אדני→主).
2. Paired ref row's rcuv2011t (fallback cu1995t cell).
3. Lexeme TC seed (majority of the lexeme's paired rows).
4. index2 identity: (a) per-verse refs at the verse's BHS key
   (`index2_refs_per_verse.tsv`, reached via the reverse of `verse_key_map.tsv`);
   (b) global normalized-label lookup. Matching uses the 22 EN **plus the word's
   BSB rendering** as candidate forms (22 EN uses Rahlfs spellings), normalized
   to `[a-z0-9]`, with slash-split labels and a Kirjath→Kiriath alias map.
   Uniqueness required (single TC, single id-prefix); matched id is written to
   exlbpID/exlblID if empty.
5. Left empty on purpose when the only "source" would be invented
   (22 `provisional` lexemes such as γέεννα, Γαλιλαῖος, ἐλαιών) → Tier C.

NameType: exlb id prefix (BP/BL) > 22 `kind` > NT `N-*-L` place rule >
4 NT extras (Λευΐτης, Νεφθαλείμ, Ἑβραῖος, Ἰσραηλίτης → person per plan Q2 note)
> Sheol → place. Result: 0 empty.

## Result

| Confidence | Rows | Meaning |
|---|---|---|
| A | 35,746 | divine glossary or zip-paired with exact token + row TC |
| B | 1,835 | 1,166 paired default/evidence rows + 622 index2 identity fills + 47 Jah divine extension |
| C | 919 | 682 curated additions + 237 TC-empty/forbidden-TC-cleared rows |

Empty cells: EN 0, TC 239 (all in C, see `tier_c_review.tsv`), NameType 0.

## Verification samples

- Gen 2:4 יהוה → LORD/上主 (divine); Gen 3:20 Eve/夏娃; 1Chr 1:1 genealogy;
  Matt 1:1 Jesus Christ David Abraham; Rev 21:2 Jerusalem/耶路撒冷;
  Isa 7:14 אדני → Lord/主.
- index2 identity fills checked: Bethel→伯特利 (BL202), Bethlehem→伯利恆 (BL218),
  Bath-shua→拔示巴 (BP416), Obed-Edom absent from index2 → stays C.
- Known cosmetic residue: index2's own TC for Jair (BP664) is 雅雷俄珥金
  (index2-internal mix-up; tagged B, in review list).

## Remaining known imprecision

- Exodus BHS-reflow region pairing is ±verses imprecise (formulaic verses,
  same-lexeme landings; documented in `phase1c_report.md`).
- `leftover_ref_tokens.tsv` lists 1,104 unpaired ref tokens (multi-token rows,
  reflow zip failures); none create empty output cells.

## Divine-TC safety net

- Full strip-based disambiguation so every יהוה row (not just marked-up forms) gets
  上主 — a `'יהו'` substring test had missed niqqud-bearing forms (6,828 rows took the
  אֲדֹנָי key); fixed and asserted (0 off-lock rows remain).
- Glossary lacks יָהּ (Jah): extended to LORD/上主, 49 rows, Tier B with
  `divine-jah` evidence (review list).
- Forbidden-TC backstop: any TC cell containing 耶和華/上帝/祂 is cleared and demoted
  to C (`forbidden-tc-cleared`, 7 rows — mis-zipped ref tokens on owner-sense
  בַּעַל and 3 יִשְׂרָאֵל rows; both classes in the review list).

## Phase 6 input

`tier_c_review.tsv` — 919 rows with per-row evidence plus the best
same-lexeme EN/TC from higher-confidence rows for comparison.
