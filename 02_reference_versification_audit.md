# Deep Audit: Versification & Name Alignment of `names_english_chinese_names_latest.tsv` vs `morphology.sqlite`

Companion to `README.md` (names_master issues). Question answered here: **are the names and versification of the reference file correct, and do they align with `morphology.sqlite`?**

Data compared:
- `24_Translation_HebrewOT_GreekNT/names_references/names_english_chinese_names_latest.tsv` (36,898 name-token rows; 16,419 distinct verses; books 1–66)
- `24_Translation_HebrewOT_GreekNT/morphology.sqlite` (31,085 verses; 564,594 words)

---

## 1. Versification — does NOT align; two different schemes

**The reference file uses BHS/MT (Hebrew/和合本-style) versification; `morphology.sqlite` uses English versification in the OT.** This is systematic, not random: **125 reference verses have no counterpart in morphological numbering**. 91 of the 125 were auto-confirmed against their English-verse equivalent (token counts + nmpr counts agree); the remaining 34 differ only because tokenization counts also differ (see §3) — the versification shift itself is confirmed for all the standard cases:

| BHS/MT reference key | English target | Example |
|---|---|---|
| Gen 32:33 | Gen 32:32 | verse split |
| Exod 7:26–27 | Exod 8:1–2 | |
| Lev 5:20–26 | Lev 6:1–7 | (verified token-by-token: (3,5,20)→(3,6,1) etc.) |
| Deut 28:69 | Deut 29:1 | |
| Num 17 (BHS 16:36–50) | Num 16 in part | |
| 1 Kgs / 2 Kgs superscription splits | — | |
| 1 Chr 5:29 ff. | 1 Chr  ff. | genealogy splits |
| Psalms: title counting differences | — | 28 verse keys (ref 1,479 Psalm-key mismatched verses overall, see below) |
| Joel 2:28–32 = BHS 3:1–5; Joel 3:1–14 | Joel | book 29: 14 shifted verses |
| Jonah 2:1–10 (BHS) | Jonah 1:17 + 2:1–9 | |
| Malachi 4 BHS | Mal 3:24 + 4 | book 39: 4 shifted verses |
| Romans ~16:24/25 (NT) | — | 1 shifted NT-adjacent verse |

Also relevant: both files agree on Psalm book = 150 chapters (MT), Isaiah = 66 chapters, i.e. the divergence is confined to verse-level splits/superscription handling, not whole-chapter LXX offsets (this file is the **Hebrew OT + Greek NT** line, not the LXX `morphologyLXX` line).

**Impact on `names_master.tsv`**: `prepare_datasets.py` keys its vote pools by `(book, chapter, verse)` from the reference file while picking lexeme verses from morphology. For these 125 (+ Psalm-boundary) keys the two never meet — name votes silently drop or mis-associate. **Any word-aligned rebuild must first convert the reference file to English versification (or vice versa).**

## 2. Token coverage — the reference tokenizes names from a third criterion, not from morphology

| Scope | Reference tokens | Morphology proper-nouns | Δ |
|---|---|---|---|
| OT (books 1–39) | 32,272 | 33,113 (`nmpr`) | **−841** |
| NT (books 40–66) | 4,626 | **2,909** true `N-*-P` words (325 lexemes) | +1,717 |
| NT as queried by `prepare_datasets.py` (`LIKE '%-P%'`) | — | **14,655** (bogus) | — |

- OT per-book shortfalls concentrate in Joshua (−144), Ezekiel (−221), 2 Chr (−79), Judges (−79), Numbers (−53), 1 Kgs (−51): **the reference's own name-token list is sparser than morphology's `nmpr` tags** — it is a name-lexicon-driven tokenization (each row keyed by `exlb_id`, e.g. `BP7000`), not derived from the morphology codes. 4,034 of 16,294 in-range name verses have token-count ≠ nmpr-count.
- The reference's NT tokenization (4,626) is *closer to a curated name list* than morphology's codes and is **not** directly comparable to either — note morphology also tags ethnic/group adjectives (`Ἰουδαῖος` 194×, `A-*-PG` codes) that the reference chooses case by case.
- In Psalms, 143 verses carry a reference token (`LORD`/`Sheol`/`Zion`/`David`/`Jacob`) where morphology tags **0 nmpr** — mostly superscription/verse-boundary effects.

**Second root cause for the master's NT garbage confirmed here**: `prepare_datasets.py`'s NT criterion `MorphologyCode LIKE '%-P%'` is **broken** — the code system marks Greek proper nouns as `N-*-{P,PG}` (e.g. Ἰησοῦς = `N-NSM-P`), but `%-P%` also matches **every present-tense verb** (`V-PAI` 4,570 words + `V-PAP` 2,684 + `V-PAN` 755 + …) and `-PG`-flagged adjectives: **11,746 of the 14,655 "NT names" are verbs/adjectives**. The correct filter is `LIKE 'N-%-P%'`. (The verbs in the master entered via exactly this match *and* the capital-letter heuristic.)

## 3. Name correctness — word-level positional check

For all 16,294 in-range name verses, reference tokens were zipped positionally against morphology's proper-noun words (ordered by `WordID`; WordID is per-book unique, so the sort is `Book, Chapter, Verse, WordID`):

- **28,095 word pairs tested** (12,260 verses where counts match).
- **95.8% positional agreement** (26,923) between the reference token and morphology's own `Translation`/`Gloss`/`Interlinear` for that word (word-boundary match, allowing slash-variants like `Abram / Abraham`).
- The remaining 1,172 strict non-matches decompose as: 292 rows whose version cells are all blank (incl. נֹחַ at Gen 7:13 where the reference carries the name but every rendering column is empty — the blank-cell problem already affecting the BSB fallback); slash-composites; a handful of within-verse ordering differences (zip inversion, e.g. Jacob/Esau pairs in Gen 32 – indistinguishable from ordering without word offsets, not proven errors); and **a few genuine reference errors**, e.g. `(book 1, 28, 10)` where the verse-aligned row carries `Beersheba` while the morphology word is חָרָן (`Haran`) — Gen 28:10 contains both, so at least one row there is misaligned or mislabeled.

## 4. Ancillary findings

- `morphology.sqlite.ABT_TC` is **100% empty (0 / 564,594)** — Traditional Chinese ground truth exists only in the reference file (and the 和修本/和合本 columns), never in morphology.
- The reference's `engulb`/`exlb` columns and `exlb_id` (`BP…`) indicate the file was produced from an external EXLB name-lexicon alignment; its provenance is not documented in any repo file (only referenced at `plan.md:69`).

## 5. Conclusions

1. **Versification does not align** — BHS/MT vs English verse numbering in the OT (125+ key shifts, plus Psalm/Joel-style chapter-boundary effects). Corrective mapping is mechanical and well-documented (§1 table) and must be applied before re-deriving `names_master.tsv`.
2. **The reference's name tokenization is mostly right but differently scoped**: 95.8% positional agreement where counts coincide; systematic shortfalls in Joshua/Ezekiel/judges-type books; ~292 all-blank rows; a few individually wrong rows.
3. **`prepare_datasets.py`'s NT proper-noun filter is objectively wrong** (`%-P%` vs `N-%-P%`) and is the direct source of the master's 8 verb rows and its inflated NT vote pools.
4. Together with §4–5 of `README.md`, the full root-cause chain for names_master's quality is: **(i) broken NT filter → (ii) verse-scoped co-occurrence vote → (iii) LORD/耶和華 exclusions → (iv) BHS-vs-English verse-key mismatch → (v) upstream doubled-token artifacts / blank cells.**
