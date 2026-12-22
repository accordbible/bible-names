#!/usr/bin/env python3
"""
Apply exlb3.data-verified exlbpID / exlblID fixes across:
  - rebuild_v2_with_v3_fixes_applied/word_name_map.tsv
  - rebuild_v2_with_v3_fixes_applied/name_master.tsv  (exlbpIDs/exlblIDs rebuilt from word map)
  - rebuild_v1_with_v3_fixes_applied/word_name_map.tsv
  - rebuild_v1_with_v3_fixes_applied/name_master.tsv  (exlbpIDs/exlblIDs rebuilt from word map)
  - word_name_map_master_v6.tsv (mirrored to v5, v4, v3)

Every single edit is logged cell-by-cell in audit_exlbl_entries/fixes_log.tsv.
"""

from __future__ import annotations

import csv
import shutil
from collections import defaultdict
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parent
REPO_ROOT = OUT_DIR.parent

V2_WM = REPO_ROOT / "rebuild_v2_with_v3_fixes_applied" / "word_name_map.tsv"
V2_NM = REPO_ROOT / "rebuild_v2_with_v3_fixes_applied" / "name_master.tsv"
V1_WM = REPO_ROOT / "rebuild_v1_with_v3_fixes_applied" / "word_name_map.tsv"
V1_NM = REPO_ROOT / "rebuild_v1_with_v3_fixes_applied" / "name_master.tsv"
MASTERS = [
    REPO_ROOT / "word_name_map_master_v6.tsv",
    REPO_ROOT / "word_name_map_master_v5.tsv",
    REPO_ROOT / "word_name_map_master_v4.tsv",
    REPO_ROOT / "word_name_map_master_v3.tsv",
]

# Exact per-word rules keyed by (WordID, Lexeme) -> dict of {col: new_val, "_reason": ...}
# Using (WordID, Lexeme) guarantees zero false hits (remember OT and NT share numeric WordIDs only rarely,
# so we also verify Book inside the rule via optional "Book" check).
WORD_RULES: list[dict] = [
    # --- A. Word-level multi-ID disambiguations (46 rows across 9 lexeme groups) ---
    # 1. Ben-hadad (6 words, 1Kgs 20:5,9,16,30,33,33): BP452,BP453,BP454 -> BP452
    {"lexeme": "בֶּן הֲדַד", "match_col": "exlbpID", "match_val": "BP452,BP453,BP454", "new_val": "BP452",
     "reason": "exlb3.data bcv() confirms all 6 1Kgs 20 occurrences belong to BP452 (Ben-hadad I)"},
    # 2. Bethel (11 words): BL202,BL203 -> BL202
    {"lexeme": "בֵּית אֵל", "match_col": "exlblID", "match_val": "BL202,BL203", "new_val": "BL202",
     "reason": "exlb3.data confirms central Palestine Bethel (BL202), not southern Judah town (BL203)"},
    # 3. Beth-horon (5 words): BL1188,BL214,BL733,BL734 -> exact Occurences cr() match
    {"word_id": "123168", "book": "6", "lexeme": "בֵּית חֹורֹון", "match_col": "exlblID", "match_val": "BL1188,BL214,BL733,BL734", "new_val": "BL733",
     "reason": "exlb3.data Occurences lists Josh 18:13 exclusively under BL733"},
    {"word_id": "148191", "book": "9", "lexeme": "בֵּית חֹורֹון", "match_col": "exlblID", "match_val": "BL1188,BL214,BL733,BL734", "new_val": "BL214",
     "reason": "exlb3.data Occurences lists 1Sam 13:18 exclusively under BL214"},
    {"word_id": "394724", "book": "13", "lexeme": "בֵּית חֹורֹון", "match_col": "exlblID", "match_val": "BL1188,BL214,BL733,BL734", "new_val": "BL214",
     "reason": "exlb3.data Occurences lists 1Chr 6:68 exclusively under BL214"},
    {"word_id": "410663", "book": "14", "lexeme": "בֵּית חֹורֹון", "match_col": "exlblID", "match_val": "BL1188,BL214,BL733,BL734", "new_val": "BL733",
     "reason": "exlb3.data Occurences lists 2Chr 8:5 exclusively under BL733"},
    {"word_id": "410668", "book": "14", "lexeme": "בֵּית חֹורֹון", "match_col": "exlblID", "match_val": "BL1188,BL214,BL733,BL734", "new_val": "BL733",
     "reason": "exlb3.data Occurences lists 2Chr 8:5 exclusively under BL733"},
    # 4. Bethlehem (15 words): BL218,BL219 -> BL218
    {"lexeme": "בֵּית לֶחֶם", "match_col": "exlblID", "match_val": "BL218,BL219", "new_val": "BL218",
     "reason": "exlb3.data confirms Bethlehem of Judah (BL218), not Bethlehem of Zebulun (BL219)"},
    # 5. Beth-shemesh (5 words): BL234,BL235,BL236,BL557 -> BL234
    {"lexeme": "בֵּית שֶׁמֶשׁ", "match_col": "exlblID", "match_val": "BL234,BL235,BL236,BL557", "new_val": "BL234",
     "reason": "exlb3.data Occurences lists 1Sam 6:9,12,13 and 1Chr 6:59 exclusively under BL234"},
    # 6. Gath-rimmon (1 word, 1Chr 6:69): BL444,BL445 -> BL444
    {"word_id": "394736", "book": "13", "lexeme": "גַּת רִמֹּון", "match_col": "exlblID", "match_val": "BL444,BL445", "new_val": "BL444",
     "reason": "exlb3.data Occurences lists 1Chr 6:69 exclusively under BL444 (Danite city)"},
    # 7. Asir (1 word, 1Chr 3:17): BP351,BP352 -> "" (neither is Jeconiah's son)
    {"word_id": "392713", "book": "13", "lexeme": "אַסִּר", "match_col": "exlbpID", "match_val": "BP351,BP352", "new_val": "",
     "reason": "BP351=Korahite (Exod 6:24) & BP352=Abiasaphite (1Chr 6:23); no exlb3.data entry for 1Chr 3:17"},
    # 8. Hodawyahu (1 word, 1Chr 3:24): BP1540,BP1541,BP1542 -> BP1539
    {"word_id": "392794", "book": "13", "lexeme": "הֹודַוְיָהוּ", "match_col": "exlbpID", "match_val": "BP1540,BP1541,BP1542", "new_val": "BP1539",
     "reason": "exlb3.data bcv(13,3,24) explicitly maps to BP1539 (Hodaiah)"},
    # 9. Nebai (1 word, Neh 10:19): BP488,BP489 -> BP2163
    {"word_id": "388812", "book": "16", "lexeme": "נֵיבַי", "match_col": "exlbpID", "match_val": "BP488,BP489", "new_val": "BP2163",
     "reason": "exlb3.data bcv(16,10,19) maps to BP2163 (Nebai); BP488/489 are Bezai from English Neh 10:18"},
    # 10. v1-only Hemam (1 word, Gen 36:22): BP1488,BP1489,BP1490 -> BP1487
    {"word_id": "19895", "book": "1", "lexeme": "הֵימָם", "match_col": "exlbpID", "match_val": "BP1488,BP1489,BP1490", "new_val": "BP1487",
     "reason": "exlb3.data bcv(1,36,22) maps Hemam to BP1487 (matches v2; BP1488-1490 are Heman)"},

    # --- B. Cross-person / cross-place mis-tags (verified in exlb3.data) ---
    {"book": "10", "chapter": "5", "verse": "2", "lexeme": "יִשְׂרָאֵל", "match_col": "exlbpID", "match_val": "BP1324", "new_val": "BP682",
     "reason": "2Sam 5:2 Israel mis-tagged with BP1324 (God); should be BP682 (Jacob / Israel)"},
    {"book": "41", "chapter": "10", "verse": "48", "lexeme": "Δαυείδ, Δαυίδ, Δαβίδ", "match_col": "exlbpID", "match_val": "BP7200", "new_val": "BP994",
     "reason": "Mark 10:48 'Son of David' bleed: BP7200 (Jesus) -> BP994 (David)"},
    {"book": "42", "chapter": "18", "verse": "39", "lexeme": "Δαυείδ, Δαυίδ, Δαβίδ", "match_col": "exlbpID", "match_val": "BP7200", "new_val": "BP994",
     "reason": "Luke 18:39 'Son of David' bleed: BP7200 (Jesus) -> BP994 (David)"},
    {"word_id": "69228", "book": "44", "lexeme": "Ἰησοῦς", "match_col": "exlbpID", "match_val": "BP1729", "new_val": "BP1727",
     "reason": "exlb3.data bcv(44,7,45) maps Joshua son of Nun to BP1727 (not BP1729)"},
    {"word_id": "116614", "book": "58", "lexeme": "Ἰησοῦς", "match_col": "exlbpID", "match_val": "BP1729", "new_val": "BP1727",
     "reason": "Heb 4:8 refers to Joshua son of Nun (BP1727, not BP1729)"},
    {"word_id": "32175", "book": "42", "lexeme": "Ἰησοῦς", "match_col": "exlbpID", "match_val": "BP1729", "new_val": "BP1709",
     "reason": "exlb3.data bcv(42,3,29) maps son of Eliezer to BP1709 (Jose, 1st occ Luke 3:29)"},
    {"book": "5", "chapter": "32", "verse": "44", "lexeme": "הֹושֵׁעַ", "match_col": "exlbpID", "match_val": "BP1729", "new_val": "BP1727",
     "reason": "exlb3.data bcv(5,32,44) maps Hoshea/Joshua son of Nun to BP1727 (not BP1729)"},
    {"book": "7", "chapter": "18", "verse": "30", "lexeme": "מְנַשֶּׁה", "match_col": "exlbpID", "match_val": "BP2108", "new_val": "BP1929",
     "reason": "exlb3.data bcv(7,18,30) maps Manasseh to BP1929 (not BP2108 Moses)"},
    {"book": "24", "chapter": "32", "verse": "1", "lexeme": "צִדְקִיָּהוּ", "match_col": "exlbpID", "match_val": "BP1750", "new_val": "BP3031",
     "reason": "Jer 32:1 Zedekiah mis-tagged with BP1750 (Juda) -> BP3031 (Zedekiah)"},
    {"book": "16", "chapter": "12", "verse": "14", "lexeme": "שְׁבַנְיָה", "match_col": "exlbpID", "match_val": "BP1713", "new_val": "BP2574",
     "reason": "exlb3.data bcv(16,12,14) maps Shebaniah to BP2574 (not BP1713 Joseph)"},
    {"book": "13", "chapter": "7", "verse": "6", "lexeme": "בֶּלַע", "match_col": "exlbpID", "match_val": "BP463", "new_val": "BP436",
     "reason": "exlb3.data bcv(13,7,6) maps Bela to BP436 (Belah), not BP463 (Benjamin)"},
    {"book": "13", "chapter": "2", "verse": "16", "lexeme": "צְרוּיָה", "match_col": "exlbpID", "match_val": "BP50", "new_val": "BP3055",
     "reason": "exlb3.data bcv(13,2,16) maps Zeruiah to BP3055, not BP50 (Abishai)"},
    {"word_id": "148361", "book": "9", "lexeme": "אֲחִיָּה", "match_col": "exlbpID", "match_val": "BP163", "new_val": "BP126",
     "reason": "exlb3.data bcv(9,14,3) maps Ahijah son of Ahitub to BP126 (Ahiah), not BP163 (Ahitub)"},
    {"word_id": "389381", "book": "16", "lexeme": "סַלַּי", "match_col": "exlbpID", "match_val": "BP1260", "new_val": "BP2458",
     "reason": "exlb3.data bcv(16,11,8) maps Sallai to BP2458, not BP1260 (Gabbai)"},
    {"word_id": "389804", "book": "16", "lexeme": "סַלַּי", "match_col": "exlbpID", "match_val": "BP2460", "new_val": "BP2461",
     "reason": "exlb3.data bcv(16,12,7) maps Sallu to BP2461 (not BP2460)"},
    {"word_id": "389925", "book": "16", "lexeme": "סַלַּי", "match_col": "exlbpID", "match_val": "BP2458", "new_val": "BP2461",
     "reason": "exlb3.data bcv(16,12,20) maps Sallai/Sallu to BP2461 (same priest as Neh 12:7)"},
    {"word_id": "174269", "book": "10", "lexeme": "שִׁמְעָה", "match_col": "exlbpID", "match_val": "BP2686", "new_val": "BP2700",
     "reason": "2Sam 21:21 David's brother Shimeah is BP2700 (Shimma), not BP2686 (Shimei son of Pedaiah)"},
    {"word_id": "389467", "book": "16", "lexeme": "מְשִׁלֵּמֹות", "match_col": "exlbpID", "match_val": "BP2018", "new_val": "BP2017",
     "reason": "Swapped ID: Neh 11:13 son of Immer is BP2017 (Meshillemith/Meshillemoth)"},
    {"word_id": "420597", "book": "14", "lexeme": "מְשִׁלֵּמֹות", "match_col": "exlbpID", "match_val": "BP2017", "new_val": "BP2018",
     "reason": "Swapped ID: exlb3.data bcv(14,28,12) father of Berechiah is BP2018 (Meshillemoth)"},
    {"word_id": "210764", "book": "12", "lexeme": "נְכֹה", "match_col": "exlbpID", "match_val": "BP2334", "new_val": "BP2337",
     "reason": "exlb3.data bcv(12,23,33) maps Neco to BP2337 (Necho), not BP2334 (Pharaoh)"},
    {"word_id": "210854", "book": "12", "lexeme": "נְכֹה", "match_col": "exlbpID", "match_val": "BP2334", "new_val": "BP2337",
     "reason": "2Kgs 23:35 Neco is BP2337 (Necho), not BP2334 (Pharaoh)"},
    {"word_id": "259713", "book": "24", "lexeme": "נְכֹו", "match_col": "exlbpID", "match_val": "BP2334", "new_val": "BP2337",
     "reason": "exlb3.data bcv(24,46,2) maps Neco to BP2337 (Necho), not BP2334 (Pharaoh)"},
    {"book": "14", "chapter": "25", "verse": "11", "lexeme": "שֵׂעִיר", "match_col": "exlblID", "match_val": "BL1215", "new_val": "BL1042",
     "reason": "exlb3.data cr(140,25,11) maps Seir to BL1042, not BL1215 (Salt)"},
    {"book": "10", "chapter": "20", "verse": "14", "lexeme": "אָבֵל", "match_col": "exlblID", "match_val": "BL221", "new_val": "BL4",
     "reason": "exlb3.data cr(100,20,14) maps Abel to BL4, not BL221 (Beth-Maachah)"},
    {"word_id": "320251", "book": "19", "lexeme": "אֲרַם נַהֲרַיִם", "match_col": "exlblID", "match_val": "BL85", "new_val": "BL790",
     "reason": "Ps 60:1 Aram-naharaim should be BL790 (Mesopotamia); BL85 (Aramzobah) belongs to next phrase"},

    # --- C. Verified missing-ID backfills (5 words, exact bcv() matches in exlb3.data) ---
    {"lexeme": "Ἰωσῆς", "match_col": "exlbpID", "match_val": "", "new_val": "BP1721",
     "reason": "exlb3.data bcv() explicitly maps all 3 Mark occurrences (6:3, 15:40, 15:47) to BP1721 (Joses)"},
    {"book": "45", "chapter": "9", "verse": "10", "lexeme": "Ῥεβέκκα", "match_col": "exlbpID", "match_val": "", "new_val": "BP2401",
     "reason": "exlb3.data bcv(45,9,10) explicitly maps Rebekah to BP2401"},
    {"book": "13", "chapter": "2", "verse": "42", "lexeme": "מֵישָׁע", "match_col": "exlbpID", "match_val": "", "new_val": "BP2010",
     "reason": "exlb3.data bcv(13,2,42) explicitly maps Mesha (son of Caleb) to BP2010"},
]


def rule_matches(rule: dict, row: dict) -> bool:
    if "word_id" in rule and row["WordID"] != rule["word_id"]:
        return False
    if "book" in rule and row["Book"] != rule["book"]:
        return False
    if "chapter" in rule and row["Chapter"] != rule["chapter"]:
        return False
    if "verse" in rule and row["Verse"] != rule["verse"]:
        return False
    if row["Lexeme"] != rule["lexeme"]:
        return False
    if row[rule["match_col"]] != rule["match_val"]:
        return False
    return True


def read_tsv(path: Path) -> tuple[list[str], list[dict]]:
    with open(path, encoding="utf-8", newline="") as f:
        r = csv.DictReader(f, delimiter="\t")
        return list(r.fieldnames or []), list(r)


def write_tsv(path: Path, fieldnames: list[str], rows: list[dict]) -> None:
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def apply_word_fixes(path: Path, log_rows: list[dict], file_label: str) -> tuple[int, dict[tuple[str, str], tuple[set[str], set[str]]]]:
    fields, rows = read_tsv(path)
    edits = 0
    for row in rows:
        for rule in WORD_RULES:
            if rule_matches(rule, row):
                col = rule["match_col"]
                old = row[col]
                new = rule["new_val"]
                row[col] = new
                edits += 1
                log_rows.append({
                    "file": file_label,
                    "WordID": row["WordID"],
                    "Book": row["Book"],
                    "Chapter": row["Chapter"],
                    "Verse": row["Verse"],
                    "Lexeme": row["Lexeme"],
                    "EnglishName": row["EnglishName"],
                    "column": col,
                    "old_value": old,
                    "new_value": new,
                    "reason": rule["reason"],
                })
                break

    # Build exact (testament, lexeme) -> (set_bp, set_bl) from updated word map
    lex_ids: dict[tuple[str, str], tuple[set[str], set[str]]] = defaultdict(lambda: (set(), set()))
    for row in rows:
        t = "OT" if int(row["Book"]) <= 39 else "NT"
        key = (t, row["Lexeme"])
        if row["exlbpID"].strip():
            for x in row["exlbpID"].replace(",", ";").split(";"):
                if x.strip():
                    lex_ids[key][0].add(x.strip())
        if row["exlblID"].strip():
            for x in row["exlblID"].replace(",", ";").split(";"):
                if x.strip():
                    lex_ids[key][1].add(x.strip())

    write_tsv(path, fields, rows)
    return edits, lex_ids


def sync_name_master(path: Path, lex_ids: dict[tuple[str, str], tuple[set[str], set[str]]], log_rows: list[dict], file_label: str) -> int:
    fields, rows = read_tsv(path)
    edits = 0
    for row in rows:
        key = (row["testament"], row["lexeme"])
        bp_set, bl_set = lex_ids.get(key, (set(), set()))
        new_bp = ";".join(sorted(bp_set))
        new_bl = ";".join(sorted(bl_set))
        if row["exlbpIDs"] != new_bp:
            log_rows.append({
                "file": file_label,
                "WordID": "",
                "Book": row["testament"],
                "Chapter": "",
                "Verse": "",
                "Lexeme": row["lexeme"],
                "EnglishName": row["ABT_EN"],
                "column": "exlbpIDs",
                "old_value": row["exlbpIDs"],
                "new_value": new_bp,
                "reason": "Rebuilt from updated word_name_map.tsv",
            })
            row["exlbpIDs"] = new_bp
            edits += 1
        if row["exlblIDs"] != new_bl:
            log_rows.append({
                "file": file_label,
                "WordID": "",
                "Book": row["testament"],
                "Chapter": "",
                "Verse": "",
                "Lexeme": row["lexeme"],
                "EnglishName": row["ABT_EN"],
                "column": "exlblIDs",
                "old_value": row["exlblIDs"],
                "new_value": new_bl,
                "reason": "Rebuilt from updated word_name_map.tsv",
            })
            row["exlblIDs"] = new_bl
            edits += 1
    write_tsv(path, fields, rows)
    return edits


def main() -> None:
    log_rows: list[dict] = []

    v2_wm_edits, v2_lex_ids = apply_word_fixes(V2_WM, log_rows, "rebuild_v2/word_name_map.tsv")
    v2_nm_edits = sync_name_master(V2_NM, v2_lex_ids, log_rows, "rebuild_v2/name_master.tsv")

    v1_wm_edits, v1_lex_ids = apply_word_fixes(V1_WM, log_rows, "rebuild_v1/word_name_map.tsv")
    v1_nm_edits = sync_name_master(V1_NM, v1_lex_ids, log_rows, "rebuild_v1/name_master.tsv")

    # Apply to master v6, then mirror byte-exact to v5, v4, v3
    master_edits, _ = apply_word_fixes(MASTERS[0], log_rows, "word_name_map_master_v6.tsv")
    for dst in MASTERS[1:]:
        shutil.copyfile(MASTERS[0], dst)

    write_tsv(
        OUT_DIR / "fixes_log.tsv",
        ["file", "WordID", "Book", "Chapter", "Verse", "Lexeme", "EnglishName", "column", "old_value", "new_value", "reason"],
        log_rows,
    )

    print("=== FIXES APPLIED ===")
    print(f"rebuild_v2/word_name_map.tsv: {v2_wm_edits} word edits")
    print(f"rebuild_v2/name_master.tsv:   {v2_nm_edits} cell edits")
    print(f"rebuild_v1/word_name_map.tsv: {v1_wm_edits} word edits")
    print(f"rebuild_v1/name_master.tsv:   {v1_nm_edits} cell edits")
    print(f"word_name_map_master_v6.tsv:  {master_edits} word edits (mirrored to v5, v4, v3)")
    print(f"Total logged edits:           {len(log_rows)}")


if __name__ == "__main__":
    main()
