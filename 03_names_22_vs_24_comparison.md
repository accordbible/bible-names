# File Comparison: `22_Translation_HebrewOT_GreekNT/translators_notes/names.tsv` vs `24_Translation_HebrewOT_GreekNT/translators_notes/names_master.tsv`

Companion to `README.md` and `02_reference_versification_audit.md` in this directory. Question: **which name file is better, and what should the merged authority look like?**

---

## Verdict (up front)

**`22_.../names.tsv` is decisively better as the lexeme→name authority.** Scored word-by-word against morphology's own word-level `Translation` column (ground truth independent of both files), the 22 file is **correct on 33,777/35,993 GT-matched occurrences (93.8%)** vs the 24 master's **25,592/35,993 (71.1%)**. The 24 file's 10,005 weighted wrong occurrences are almost all the co-occurrence-vote garbage already catalogued in `README.md`. However, the 24 master has two genuine advantages you lose by simply adopting 22: BSB-conventional spellings for well-attested names, and the Traditional Chinese column.

## 1. The two files at a glance

| | `22_.../names.tsv` | `24_.../names_master.tsv` |
|---|---|---|
| Rows | 3,078 (2,518 hebrew + 560 greek) | 3,598 (2,516 OT + 1,082 NT) |
| Key | lexeme (unique) | (testament, lexeme) (unique) |
| Name columns | `english` only (per-verse BSB handled at verse level) | `ABT_EN` + `ABT_TC` |
| Typing | `kind`: person/place/gentilic/title (37 titles!) | `testament` only |
| Naming method | lexeme → each occurrence paired with BSB; `bsb_votes` counted; `esv_majority` cross-checked; verdicts documented per row | verse-scoped co-occurrence majority vote (broken — see `README.md` §3) |
| Evidence columns | `bsb_votes`, `other_bsb`, `esv_majority`, `status`, `exception` | none |
| QA artifacts | 0 empty names, 0 doubled tokens | 272 flagged rows (5 empty EN, 31 empty TC, 23 doubled tokens, 8 verbs, …) |
| יְהוָה (6,828) | `LORD` (`split`, correct; principle in `principles.md:7`) | `Israel/以色列` ❌ |
| אֲדֹנָי (438) | `Lord` (`glossary`; `Lord GOD` pair rule documented) | `GOD/以色列` ❌ |
| יָהּ (49) | `LORD` | (24: not LORD) |
| NT garbage (verbs as names) | none — kinds prevent it | 8 verbs + ~167 heuristic rows |
| NT proper-noun filter | curated; broader than `N-*-P` by design (incl. titles/gentilics) | `MorphologyCode LIKE '%-P%'` — objectively wrong, 11,746/14,655 are verbs/adjectives (`02` audit §2) |
| Counts vs morphology | hebrew: 2,518/2,518 exact match vs `nmpr` | all exact vs same criteria |
| Chinese | **absent** | present (和合本 base, adopting 和合本修訂版 readings only where the revision differs; 99.4% of strings match the 和合本/修訂版 conventions) |
| Design philosophy | translation-time: `split` rows defer to the verse's own `bsb` cell (per-verse disambiguation, e.g. Ἰούδας = Judas/Judah/Jude) | one collapsed name per lexeme, no disambiguation |

The 22 file is governed by `22_Translation_HebrewOT_GreekNT/translators_notes/principles.md` — a written decision log: `פָּרַשׁ`-style statuses, provisional rows are explicit gates that must be confirmed before the containing book is translated, and 287 such `provisional` rows are documented as not-yet-spellings. It belongs to a book-by-book build pipeline (`build_*.py`) where these gates are actually consumed.

## 2. Method: an independent ground truth

To rank the two files without circularity, morphology's own **word-level `Translation` column** was used: for each shared lexeme, its majority word-level translation across all tagged occurrences becomes the expected name (e.g. יְהוָה → 'LORD', עַנְתֹתִיָּה → 'Anthothijah'). Each file's spelling wins iff it word-boundary-matches that ground truth. 2,826 of 2,996 shared lexemes carry a usable ground-truth translation.

## 3. Results

### Row-level (2,826 shared lexemes with GT)

| Outcome | Lexemes |
|---|---|
| Both match GT | 1,165 |
| **Only 22 matches GT** | **946** |
| Only 24 matches GT | 202 |
| Neither | 513 |

### Occurrence-weighted (35,993 occurrences on shared lexemes)

| Outcome | Occurrences |
|---|---|
| Both match GT | 24,702 |
| **Only 22 matches GT (weight of 24's errors)** | **9,075** |
| Only 24 matches GT (weight of 22's spellings) | 890 |
| Neither matches | 1,326 |
| **22 correct** | **33,777 = 93.8%** |
| **24 correct** | **25,592 = 71.1%** |

### What the disagreements are made of (2,996 shared lexemes, unweighted)

| Category | Lexemes | Examples |
|---|---|---|
| Both spellings agree (normalised) | 1,273 | David, Moses, Jerusalem… |
| 24 row flagged in `flagged_rows.tsv` (garbage/artifact) | 164 | יְהוָה `Israel`, אֲדֹנָי `GOD`, בֵּית אֵל `Israel`, עַמּוֹן `Ammonites Ammonites` |
| 24's vote garbage **not caught by the Israel-flagging** (silent errors) | ~1,000 (inside the "1,531 variants" bucket) | פֶּרֶץ עֻזָּה `David` (22: `Peretsuza`), נְכוֹ `Josiah` (22: `Neko`), חֲצַרְמָוֶת `Joktan`, מִכְרִי `Ibneiah`, גָּזֵז `Haran`, Ἰωδά `Maath`, בְּנֵי לֶחֶם-class confusions |
| Genuine spelling conventions (22 transliteration style vs BSB/24) | smaller remainder | צִדְקִיָּה `Tsidqiya` (22) vs `Zedekiah` (24, GT); בִּנּוּי `Binuy`/`Binnui`; עֹבַדְיָה `Obadya`/`Obadiah`; תַּחַת `Tahat`/`Tahath`; חֻפִּים `Huppites`/`Shuppites` |

Interpretation:
- Where 24 wins (202 lexemes / 890 occurrences), it is almost always a *spelling-convention* win — 24's BSB-first vote happened to absorb the common, BSB-conventional spelling (`Zedekiah`, `Iddo`, `Jehoahaz`) where 22's own transliteration style (`Tsidqiya`, `Ido`, `Yoahaz`) diverges from both BSB and morphology's glosses.
- Where 22 wins (946 lexemes / **9,075 occurrences**), it is almost always a *semantic* win — the 24 file names the wrong entity entirely because co-occurrence votes are not word-aligned (Anthothijah→Hananiah, Elidad→Benjamin, Baladan→Hezekiah, Nebaioth→Ishmael, Lamech→Cainan, Tebeth→Esther, Augustus→Caesar, …).
- The silent-error bucket means the true 24 error rate is materially higher than the 272 flagged rows (the vote produces non-Israel garbage exactly the same way).

## 4. Coverage trade-offs

- **Unique to 24: 602 lexemes** — 598 are products of the broken NT heuristic (incl. the 8 verbs); only **4 are genuine proper nouns** the 22 file does not carry: Λευΐτης (`Levite`), Νεφθαλείμ (`Naphtali`, NT quotes), Ἑβραῖος (`Hebrews`-as-gentilic), Ἰσραηλίτης (`Israelite`; 24's value is contaminated → `Israel`).
- **Unique to 22: 82 lexemes** — mostly `title`/`place` kinds that the 24 heuristic's criteria miss: γέεννα, χερουβίμ, σαβαώθ (`Hosts`), κέδρος (`Kidron`), κορβᾶν, ζηλωτής, אֲשֵׁרָה (`Asherah`), יְגַר (`Jegar-sahadutha`), … — real translation-note material absent from the 24 file.
- The 22 file's Greek counts intentionally exceed `N-*-P` (160 count mismatches by design: e.g. Σιών 7 vs 0, Ἰουδαῖος 194) — a feature, since morphology's own code system under-tags ethnic adjectives and titles.

## 5. Weaknesses of the 22 file (to keep in mind)

1. **No Chinese column** — it is English-only; TC must come from elsewhere (the 24 master's TC column — 和合本 base with selective 修訂版 readings — is the better starting point for that column, minus its 47 contamination rows).
2. **287 `provisional` rows are unconfirmed spellings** by its own principles — usable only after review (the file self-documents this; the 24 file hides equally many silent errors with no marker).
3. Minor hygiene warts: one row's `status` cell contains a sentence (`bsb Numbers 33:28 … Mithkah is printed.`); transliteration-style spellings (Beytsemes, Qiryatyearim, Yoahaz) diverge from BSB/modern-English convention in ~hundreds of rows — a deliberate own-voice choice, but different from the ABT/BSB-facing convention the 24 directory's README commits to.

## 6. Recommendation — build the merged authority from the 22 file

1. **Adopt `22_.../names.tsv` as the lexeme→English authority** (93.8% GT-correct, per-verse split design, documented evidence per row).
2. For the ABT edition, override 22's transliteration-style rows with the BSB-conventional spelling wherever GT or `esv_majority`/`bsb` evidence supports it — i.e. keep the *BSB-first spelling rule* (correctly stated in `24_.../README.md`) but apply it to word-aligned evidence, not verse-vote pools.
3. **Harvest TC from the 24 master** after clearing the 47 `以色列`-type contaminated rows, and verify the rest against `rcuv2011t`/`cu1995t` word evidence.
4. Correct the four genuinely missing NT gentilic lexemes (§4) and import the 82 title/place kinds.
5. Fix the upstream defects from `02_reference_versification_audit.md` before any regeneration: correct NT filter `N-%-P%`, versification mapping, doubled-token rows, blank cells.

| | Recommendation |
|---|---|
| Name authority (EN) | **22_.../names.tsv** |
| TC column source | 24 master (cleaned) |
| Spelling convention | BSB-first, resolved word-aligned, not by verse votes |
| 24 master as-is | **not fit for consumption** — 71.1% weighted GT-correct, silent errors beyond the flagged 272 |

## 7. Comparables used

- `24b_names_master_issues/README.md` — the 24 master's issue catalogue (272 flagged rows + derivation mechanism)
- `24b_names_master_issues/02_reference_versification_audit.md` — versification/tokenization audit and the `%-P%` filter defect
- `22_Translation_HebrewOT_GreekNT/translators_notes/principles.md` — the 22 file's decision log
- Ground truth scoring script is one-pass `GROUP BY Lexeme` over `morphology.sqlite` (`Translation` of `nmpr` words and `N-%-P%` words); numbers dated 2026-12-17
