# Phase 5 report — lexeme master aggregation

Inputs: `rebuild/word_name_map.tsv` (38,500 rows) + 22 file + glossary.
Deliverables: `rebuild/name_master.tsv` (3,067 lexemes), `rebuild/name_overrides_by_verse.tsv` (1,409 rows).

## Reconciliation

- `sum(master.count)` == 38,500 == word-map rows == Phase-2 spine. Gate passed.
- 3,067 lexemes; 3,063 covered by the 22 file (the 4 NT extras carry status `code`).

## Master columns

lexeme, testament (OT/NT), kind (22 taxonomy: person/place/gentilic/title), count,
ABT_EN, ABT_TC, bsb_votes, esv_majority_22 (carried from the 22 file verbatim),
status (22 scheme: bsb/split/glossary/provisional/code), exception (22 original
exception text + auto summary of variant counts), exlbpIDs, exlblIDs
(semi-colon-joined ids seen on the lexeme's word rows), EN_variants, TC_variants.

Default selection per lexeme = majority over its word rows; tie-break chain:
(1) majority among ref-token-paired rows, (2) agreement with the 22 english,
(3) first-seen. TC default chain: row-rcuv2011t evidence first.

Selected defaults spot-checks:
- יְהוָה → LORD/上主 (6,828; 'split' status carries the 314 Lord-GOD-pair rows),
  אֲדֹנָי → Lord/主 (438), יָהּ → LORD/上主 (49, user-confirmed 2026-12-17).
- שְׁלֹמֹה → Solomon/所羅門 (293) — after fixing a niqqud-strip collision
  (שְׁלֹמֹה Solomon and שַׂלְמָה Salma both strip to 'שלמה'; the 22 lookup now keeps
  all collision candidates and disambiguates by BSB rendering, else row count).
- Λευΐτης → Levite/利未 (the 22-file-absent NT extra, kind resolved via BP id).

## Overrides (`name_overrides_by_verse.tsv`)

Word rows whose (ABT_EN, ABT_TC) differ from the lexeme default:
- 1,306 rows with a ref-token-anchored EN (`token:` in Evidence) — genuine BSB/和修本
  per-verse renderings: Egyptians/Egypt 麥西/埃及, Arameans/Paddan-aram, Peter 西門‧彼得,
  GOD-pair rows (314, TC 上主 with the pair-TC question still open for review).
- 103 rows with non-token routes (divine-pair without cell evidence, BSB `rendering`
  spellings such as Galeed, provisional lexemes like ἐλαιών) — flagged, Phase 6 reviews
  any that look wrong.
- Function-word tokens ('of'/'to' from cell splits like "of Solomon" / "To Timothy")
  are demoted to the lexeme default for EN (pairing keeps consuming the split cell).

## Fixes fed back into phase34_assign.py during Phase 5

1. niqqud-strip collision in the 22-lexeme dict (Solomon/Salma) — collision-aware
   `r22_pick` with rendering/count disambiguation.
2. bare function-word tokens demoted from EN (FUNC_TOK_EN set): leftover
   function-word EN values dropped to 0 (the 5 'On' rows are the legitimate city אוֹן).
3. Jah יָהּ → LORD/上主, user-confirmed 2026-12-17 (49 rows, Tier A).

## Open items for Phase 6 (in review file)

- 314 "Lord GOD" pair rows: TC currently 上主 (alternative 主上主 undecided).
- 235 TC-empty rows (118+ lexemes: index2-absent hapaxes, 22-provisional NT).
- 682 curated additions.
- Override rows whose EN came without token evidence.
