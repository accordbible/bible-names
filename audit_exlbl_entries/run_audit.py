#!/usr/bin/env python3
"""
Full audit of exlbpIDs / exlblIDs in rebuild_v2_with_v3_fixes_applied/name_master.tsv
against the authoritative SQLite vector databases:
  - /home/eliran/biblemate/data/vectors/exlbp.db  (table: exlbp, cols: path, entry)
  - /home/eliran/biblemate/data/vectors/exlbl.db  (table: exlbl, cols: path, entry)

All outputs are written to the same directory as this script.
Source files and databases are opened read-only and never modified.
"""

from __future__ import annotations

import csv
import os
import re
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parent
REPO_ROOT = OUT_DIR.parent
NAME_MASTER = REPO_ROOT / "rebuild_v2_with_v3_fixes_applied" / "name_master.tsv"
WORD_MAP = REPO_ROOT / "rebuild_v2_with_v3_fixes_applied" / "word_name_map.tsv"
EXLBP_DB = Path("/home/eliran/biblemate/data/vectors/exlbp.db")
EXLBL_DB = Path("/home/eliran/biblemate/data/vectors/exlbl.db")

BOOKS = {
    1: "Gen", 2: "Exod", 3: "Lev", 4: "Num", 5: "Deut", 6: "Josh", 7: "Judg", 8: "Ruth",
    9: "1Sam", 10: "2Sam", 11: "1Kgs", 12: "2Kgs", 13: "1Chr", 14: "2Chr", 15: "Ezra", 16: "Neh",
    17: "Esth", 18: "Job", 19: "Ps", 20: "Prov", 21: "Eccl", 22: "Song", 23: "Isa", 24: "Jer",
    25: "Lam", 26: "Ezek", 27: "Dan", 28: "Hos", 29: "Joel", 30: "Amos", 31: "Obad", 32: "Jonah",
    33: "Mic", 34: "Nah", 35: "Hab", 36: "Zeph", 37: "Hag", 38: "Zech", 39: "Mal",
    40: "Matt", 41: "Mark", 42: "Luke", 43: "John", 44: "Acts", 45: "Rom", 46: "1Cor", 47: "2Cor",
    48: "Gal", 49: "Eph", 50: "Phil", 51: "Col", 52: "1Thess", 53: "2Thess", 54: "1Tim", 55: "2Tim",
    56: "Titus", 57: "Phlm", 58: "Heb", 59: "Jas", 60: "1Pet", 61: "2Pet", 62: "1John", 63: "2John",
    64: "3John", 65: "Jude", 66: "Rev",
}

DIVINE_BP_IDS = {"BP1324", "BP7000", "BP7100", "BP7200"}


def load_db(db_path: Path, table: str) -> dict[str, str]:
    con = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    try:
        cur = con.cursor()
        cur.execute(f"SELECT path, entry FROM {table}")
        return {str(k).strip(): (str(v).strip() if v is not None else "") for k, v in cur.fetchall()}
    finally:
        con.close()


def split_ids(val: str | None) -> list[str]:
    if not val:
        return []
    return [x.strip() for x in re.split(r"[;,]", val) if x.strip()]


def norm_token(s: str) -> str:
    return re.sub(r"[^a-z0-9]", "", s.lower())


def entry_tokens(entry: str) -> set[str]:
    parts = re.split(r"[/,|]", entry)
    toks = {norm_token(p) for p in parts if norm_token(p)}
    return toks


def fmt_ref(book: str, chap: str, verse: str) -> str:
    b = BOOKS.get(int(book), f"B{book}")
    return f"{b} {chap}:{verse}"


def tokens_overlap(a: set[str], b: set[str]) -> bool:
    if a & b:
        return True
    for x in a:
        for y in b:
            if len(x) >= 4 and len(y) >= 4 and (x in y or y in x):
                return True
    return False


def classify_multi_ids(ids: list[str], db: dict[str, str], abt_en: str, is_bp: bool) -> tuple[str, list[str]]:
    entries = [db.get(i, "<MISSING>") for i in ids]
    unique_norm_sets = [entry_tokens(e) for e in entries]
    unique_exact = sorted(set(entries))

    if any(e == "<MISSING>" for e in entries):
        return "missing_in_db", unique_exact

    if is_bp and all(i in DIVINE_BP_IDS for i in ids):
        return "divine_reference_group", unique_exact

    # Exact same entry string across all IDs
    if len(set(entries)) == 1:
        return "homonymous_same_entry", unique_exact

    # Check if every ID shares at least one normalized token with the first ID or with ABT_EN
    base_tokens = entry_tokens(abt_en)
    all_share_abt = all(tokens_overlap(base_tokens, ts) for ts in unique_norm_sets) if base_tokens else False
    all_pairwise = all(tokens_overlap(unique_norm_sets[0], ts) for ts in unique_norm_sets[1:])

    if all_pairwise or all_share_abt:
        return "variant_or_alias_same_name", unique_exact

    if is_bp and any(i in DIVINE_BP_IDS for i in ids):
        return "mixed_with_divine_id", unique_exact

    return "mixed_distinct_entries", unique_exact


def write_tsv(path: Path, fieldnames: list[str], rows: list[dict]) -> None:
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main() -> None:
    bp_db = load_db(EXLBP_DB, "exlbp")
    bl_db = load_db(EXLBL_DB, "exlbl")

    # Reverse index for exact normalized entry lookup
    bp_by_norm: dict[str, list[str]] = defaultdict(list)
    bp_by_exact: dict[str, list[str]] = defaultdict(list)
    for k, v in sorted(bp_db.items()):
        bp_by_exact[v].append(k)
        for t in entry_tokens(v):
            bp_by_norm[t].append(k)

    bl_by_norm: dict[str, list[str]] = defaultdict(list)
    bl_by_exact: dict[str, list[str]] = defaultdict(list)
    for k, v in sorted(bl_db.items()):
        bl_by_exact[v].append(k)
        for t in entry_tokens(v):
            bl_by_norm[t].append(k)

    # Load name_master
    with open(NAME_MASTER, encoding="utf-8") as f:
        nm_rows = list(csv.DictReader(f, delimiter="\t"))

    # Load word_name_map and index by (testament, lexeme)
    word_bp_counts: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    word_bl_counts: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    word_bp_refs: dict[tuple[str, str], dict[str, list[str]]] = defaultdict(lambda: defaultdict(list))
    word_bl_refs: dict[tuple[str, str], dict[str, list[str]]] = defaultdict(lambda: defaultdict(list))
    word_unassigned: Counter[tuple[str, str]] = Counter()
    word_total: Counter[tuple[str, str]] = Counter()

    nm_bp_used: set[str] = set()
    nm_bl_used: set[str] = set()

    word_multi_rows: list[dict] = []

    with open(WORD_MAP, encoding="utf-8") as f:
        wm_rows = list(csv.DictReader(f, delimiter="\t"))

    for r in wm_rows:
        testament = "OT" if int(r["Book"]) <= 39 else "NT"
        key = (testament, r["Lexeme"])
        word_total[key] += 1
        ref = fmt_ref(r["Book"], r["Chapter"], r["Verse"])
        b_ids = split_ids(r["exlbpID"])
        l_ids = split_ids(r["exlblID"])

        if not b_ids and not l_ids:
            word_unassigned[key] += 1

        for bid in b_ids:
            word_bp_counts[key][bid] += 1
            if len(word_bp_refs[key][bid]) < 3 and ref not in word_bp_refs[key][bid]:
                word_bp_refs[key][bid].append(ref)

        for lid in l_ids:
            word_bl_counts[key][lid] += 1
            if len(word_bl_refs[key][lid]) < 3 and ref not in word_bl_refs[key][lid]:
                word_bl_refs[key][lid].append(ref)

        if len(b_ids) > 1 or len(l_ids) > 1 or (b_ids and l_ids):
            id_type = "exlbpID" if len(b_ids) > 1 else ("exlblID" if len(l_ids) > 1 else "both")
            ids = b_ids if id_type == "exlbpID" else (l_ids if id_type == "exlblID" else b_ids + l_ids)
            db = bp_db if id_type == "exlbpID" else bl_db
            if id_type == "both":
                resolved = "; ".join(
                    [f"{i}={bp_db.get(i, '<MISSING>')}" for i in b_ids]
                    + [f"{i}={bl_db.get(i, '<MISSING>')}" for i in l_ids]
                )
            else:
                resolved = "; ".join(f"{i}={db.get(i, '<MISSING>')}" for i in ids)
            word_multi_rows.append({
                "WordID": r["WordID"],
                "ref": ref,
                "testament": testament,
                "Word": r["Word"],
                "Lexeme": r["Lexeme"],
                "EnglishName": r["EnglishName"],
                "ChineseName": r["ChineseName"],
                "NameType": r["NameType"],
                "issue_type": id_type,
                "exlbpID": r["exlbpID"],
                "exlblID": r["exlblID"],
                "resolved_entries": resolved,
                "Confidence": r["Confidence"],
                "Evidence": r["Evidence"],
            })

    # Collect usage sets from name_master
    for r in nm_rows:
        nm_bp_used.update(split_ids(r["exlbpIDs"]))
        nm_bl_used.update(split_ids(r["exlblIDs"]))

    # 1. multi exlbpIDs in name_master
    multi_bp_rows: list[dict] = []
    # 2. multi exlblIDs in name_master
    multi_bl_rows: list[dict] = []
    # 3. both exlbpIDs and exlblIDs in name_master
    both_rows: list[dict] = []
    # 4. neither ID in name_master
    missing_rows: list[dict] = []
    # 5. entry mismatches (name_master ABT_EN vs resolved DB entries)
    mismatch_rows: list[dict] = []

    for r in nm_rows:
        key = (r["testament"], r["lexeme"])
        b_ids = split_ids(r["exlbpIDs"])
        l_ids = split_ids(r["exlblIDs"])
        abt_en = r["ABT_EN"]
        abt_toks = entry_tokens(abt_en)

        if len(b_ids) > 1:
            cls, uniq = classify_multi_ids(b_ids, bp_db, abt_en, is_bp=True)
            resolved = "; ".join(f"{i}={bp_db.get(i, '<MISSING>')}" for i in b_ids)
            wcounts = "; ".join(f"{i}:{word_bp_counts[key].get(i, 0)}" for i in b_ids)
            wrefs = "; ".join(f"{i}:{'/'.join(word_bp_refs[key].get(i, []))}" for i in b_ids)
            multi_bp_rows.append({
                "testament": r["testament"],
                "lexeme": r["lexeme"],
                "LexicalEntry": r["LexicalEntry"],
                "kind": r["kind"],
                "count": int(r["count"]),
                "ABT_EN": abt_en,
                "ABT_TC": r["ABT_TC"],
                "num_exlbpIDs": len(b_ids),
                "exlbpIDs": ";".join(b_ids),
                "resolved_entries": resolved,
                "unique_entries": " | ".join(uniq),
                "classification": cls,
                "word_counts_by_id": wcounts,
                "word_unassigned_count": word_unassigned[key],
                "sample_refs_by_id": wrefs,
                "also_has_exlblIDs": ";".join(l_ids),
            })

        if len(l_ids) > 1:
            cls, uniq = classify_multi_ids(l_ids, bl_db, abt_en, is_bp=False)
            resolved = "; ".join(f"{i}={bl_db.get(i, '<MISSING>')}" for i in l_ids)
            wcounts = "; ".join(f"{i}:{word_bl_counts[key].get(i, 0)}" for i in l_ids)
            wrefs = "; ".join(f"{i}:{'/'.join(word_bl_refs[key].get(i, []))}" for i in l_ids)
            multi_bl_rows.append({
                "testament": r["testament"],
                "lexeme": r["lexeme"],
                "LexicalEntry": r["LexicalEntry"],
                "kind": r["kind"],
                "count": int(r["count"]),
                "ABT_EN": abt_en,
                "ABT_TC": r["ABT_TC"],
                "num_exlblIDs": len(l_ids),
                "exlblIDs": ";".join(l_ids),
                "resolved_entries": resolved,
                "unique_entries": " | ".join(uniq),
                "classification": cls,
                "word_counts_by_id": wcounts,
                "word_unassigned_count": word_unassigned[key],
                "sample_refs_by_id": wrefs,
                "also_has_exlbpIDs": ";".join(b_ids),
            })

        if b_ids and l_ids:
            bp_total = sum(word_bp_counts[key].values())
            bl_total = sum(word_bl_counts[key].values())
            both_rows.append({
                "testament": r["testament"],
                "lexeme": r["lexeme"],
                "LexicalEntry": r["LexicalEntry"],
                "kind": r["kind"],
                "count": int(r["count"]),
                "ABT_EN": abt_en,
                "ABT_TC": r["ABT_TC"],
                "num_bp": len(b_ids),
                "num_bl": len(l_ids),
                "bp_word_occurrences": bp_total,
                "bl_word_occurrences": bl_total,
                "unassigned_word_occurrences": word_unassigned[key],
                "exlbpIDs_resolved": "; ".join(f"{i}={bp_db.get(i, '<MISSING>')}" for i in b_ids),
                "exlblIDs_resolved": "; ".join(f"{i}={bl_db.get(i, '<MISSING>')}" for i in l_ids),
            })

        if not b_ids and not l_ids:
            bp_cands = sorted(set().union(*(bp_by_norm.get(t, []) for t in abt_toks))) if abt_toks else []
            bl_cands = sorted(set().union(*(bl_by_norm.get(t, []) for t in abt_toks))) if abt_toks else []
            missing_rows.append({
                "testament": r["testament"],
                "lexeme": r["lexeme"],
                "LexicalEntry": r["LexicalEntry"],
                "kind": r["kind"],
                "count": int(r["count"]),
                "ABT_EN": abt_en,
                "ABT_TC": r["ABT_TC"],
                "status": r["status"],
                "candidate_exlbp_count": len(bp_cands),
                "candidate_exlbp": "; ".join(f"{i}={bp_db[i]}" for i in bp_cands[:10]),
                "candidate_exlbl_count": len(bl_cands),
                "candidate_exlbl": "; ".join(f"{i}={bl_db[i]}" for i in bl_cands[:10]),
            })

        # Check individual IDs whose DB entry doesn't overlap ABT_EN
        for id_col, ids, db in [("exlbpIDs", b_ids, bp_db), ("exlblIDs", l_ids, bl_db)]:
            for i in ids:
                if i in DIVINE_BP_IDS:
                    continue
                e = db.get(i, "<MISSING>")
                if e == "<MISSING>" or not tokens_overlap(abt_toks, entry_tokens(e)):
                    wcnt = (word_bp_counts if id_col == "exlbpIDs" else word_bl_counts)[key].get(i, 0)
                    refs = (word_bp_refs if id_col == "exlbpIDs" else word_bl_refs)[key].get(i, [])
                    mismatch_rows.append({
                        "testament": r["testament"],
                        "lexeme": r["lexeme"],
                        "LexicalEntry": r["LexicalEntry"],
                        "count": int(r["count"]),
                        "ABT_EN": abt_en,
                        "ABT_TC": r["ABT_TC"],
                        "id_column": id_col,
                        "id": i,
                        "db_entry": e,
                        "id_count_in_row": len(ids),
                        "word_occurrences": wcnt,
                        "sample_refs": "/".join(refs),
                    })

    # Sort outputs by impact
    multi_bp_rows.sort(key=lambda x: (-x["count"], x["testament"], x["ABT_EN"]))
    multi_bl_rows.sort(key=lambda x: (-x["count"], x["testament"], x["ABT_EN"]))
    both_rows.sort(key=lambda x: (-x["count"], x["testament"], x["ABT_EN"]))
    missing_rows.sort(key=lambda x: (-x["count"], x["testament"], x["ABT_EN"]))
    word_multi_rows.sort(key=lambda x: (x["issue_type"], int(x["WordID"])))
    mismatch_rows.sort(key=lambda x: (-x["word_occurrences"], -x["count"], x["ABT_EN"]))

    # 6 & 7. DB duplicate entries
    dup_bp_rows = [
        {
            "entry": entry,
            "path_count": len(paths),
            "used_in_name_master_count": sum(1 for p in paths if p in nm_bp_used),
            "paths": ";".join(paths),
            "used_paths": ";".join(p for p in paths if p in nm_bp_used),
        }
        for entry, paths in bp_by_exact.items()
        if len(paths) > 1
    ]
    dup_bp_rows.sort(key=lambda x: (-x["path_count"], x["entry"]))

    dup_bl_rows = [
        {
            "entry": entry,
            "path_count": len(paths),
            "used_in_name_master_count": sum(1 for p in paths if p in nm_bl_used),
            "paths": ";".join(paths),
            "used_paths": ";".join(p for p in paths if p in nm_bl_used),
        }
        for entry, paths in bl_by_exact.items()
        if len(paths) > 1
    ]
    dup_bl_rows.sort(key=lambda x: (-x["path_count"], x["entry"]))

    # Write all TSV files
    write_tsv(
        OUT_DIR / "audit_multi_exlbp.tsv",
        [
            "testament", "lexeme", "LexicalEntry", "kind", "count", "ABT_EN", "ABT_TC",
            "num_exlbpIDs", "exlbpIDs", "resolved_entries", "unique_entries", "classification",
            "word_counts_by_id", "word_unassigned_count", "sample_refs_by_id", "also_has_exlblIDs",
        ],
        multi_bp_rows,
    )
    write_tsv(
        OUT_DIR / "audit_multi_exlbl.tsv",
        [
            "testament", "lexeme", "LexicalEntry", "kind", "count", "ABT_EN", "ABT_TC",
            "num_exlblIDs", "exlblIDs", "resolved_entries", "unique_entries", "classification",
            "word_counts_by_id", "word_unassigned_count", "sample_refs_by_id", "also_has_exlbpIDs",
        ],
        multi_bl_rows,
    )
    write_tsv(
        OUT_DIR / "audit_both_bp_and_bl.tsv",
        [
            "testament", "lexeme", "LexicalEntry", "kind", "count", "ABT_EN", "ABT_TC",
            "num_bp", "num_bl", "bp_word_occurrences", "bl_word_occurrences",
            "unassigned_word_occurrences", "exlbpIDs_resolved", "exlblIDs_resolved",
        ],
        both_rows,
    )
    write_tsv(
        OUT_DIR / "audit_word_level_multi_ids.tsv",
        [
            "WordID", "ref", "testament", "Word", "Lexeme", "EnglishName", "ChineseName",
            "NameType", "issue_type", "exlbpID", "exlblID", "resolved_entries",
            "Confidence", "Evidence",
        ],
        word_multi_rows,
    )
    write_tsv(
        OUT_DIR / "audit_missing_ids.tsv",
        [
            "testament", "lexeme", "LexicalEntry", "kind", "count", "ABT_EN", "ABT_TC", "status",
            "candidate_exlbp_count", "candidate_exlbp", "candidate_exlbl_count", "candidate_exlbl",
        ],
        missing_rows,
    )
    write_tsv(
        OUT_DIR / "audit_db_duplicate_entries_exlbp.tsv",
        ["entry", "path_count", "used_in_name_master_count", "paths", "used_paths"],
        dup_bp_rows,
    )
    write_tsv(
        OUT_DIR / "audit_db_duplicate_entries_exlbl.tsv",
        ["entry", "path_count", "used_in_name_master_count", "paths", "used_paths"],
        dup_bl_rows,
    )
    write_tsv(
        OUT_DIR / "audit_entry_mismatches.tsv",
        [
            "testament", "lexeme", "LexicalEntry", "count", "ABT_EN", "ABT_TC",
            "id_column", "id", "db_entry", "id_count_in_row", "word_occurrences", "sample_refs",
        ],
        mismatch_rows,
    )

    # Print summary statistics for README authoring
    bp_cls = Counter(r["classification"] for r in multi_bp_rows)
    bl_cls = Counter(r["classification"] for r in multi_bl_rows)
    mm_cls = Counter(r["id_column"] for r in mismatch_rows)
    wm_cls = Counter(r["issue_type"] for r in word_multi_rows)

    print("=== SUMMARY ===")
    print(f"DB exlbp: {len(bp_db)} paths, {len(bp_by_exact)} distinct entries, {len(dup_bp_rows)} duplicate entries")
    print(f"DB exlbl: {len(bl_db)} paths, {len(bl_by_exact)} distinct entries, {len(dup_bl_rows)} duplicate entries")
    print(f"name_master rows: {len(nm_rows)}")
    print(f"  multi_exlbpIDs: {len(multi_bp_rows)} -> {dict(bp_cls)}")
    print(f"  multi_exlblIDs: {len(multi_bl_rows)} -> {dict(bl_cls)}")
    print(f"  both_bp_and_bl: {len(both_rows)}")
    print(f"  neither (missing both): {len(missing_rows)}")
    print(f"    with BP exact/norm candidate: {sum(1 for r in missing_rows if r['candidate_exlbp_count']>0)}")
    print(f"    with BL exact/norm candidate: {sum(1 for r in missing_rows if r['candidate_exlbl_count']>0)}")
    print(f"    with NO candidate in either DB: {sum(1 for r in missing_rows if r['candidate_exlbp_count']==0 and r['candidate_exlbl_count']==0)}")
    print(f"word_name_map multi-ID rows: {len(word_multi_rows)} -> {dict(wm_cls)}")
    print(f"entry_mismatches (ID entry doesn't loosely match ABT_EN): {len(mismatch_rows)} -> {dict(mm_cls)}")
    print(f"  in single-ID rows: {sum(1 for r in mismatch_rows if r['id_count_in_row']==1)}")
    print(f"  in multi-ID rows: {sum(1 for r in mismatch_rows if r['id_count_in_row']>1)}")
    print("\n--- multi_exlbp: mixed_distinct_entries & mixed_with_divine_id (all, top 25) ---")
    for r in [x for x in multi_bp_rows if x["classification"].startswith("mixed")][:25]:
        print(f"  {r['testament']} {r['lexeme']} ({r['ABT_EN']}/{r['ABT_TC']}, n={r['count']}): [{r['classification']}] {r['resolved_entries']} | wcounts={r['word_counts_by_id']}")
    print("\n--- multi_exlbl: mixed_distinct_entries (all) ---")
    for r in [x for x in multi_bl_rows if x["classification"] == "mixed_distinct_entries"]:
        print(f"  {r['testament']} {r['lexeme']} ({r['ABT_EN']}/{r['ABT_TC']}, n={r['count']}): {r['resolved_entries']} | wcounts={r['word_counts_by_id']}")
    print("\n--- top 15 entry mismatches by word_occurrences ---")
    for r in mismatch_rows[:15]:
        print(f"  {r['testament']} {r['lexeme']} ({r['ABT_EN']}) {r['id_column']}={r['id']} ({r['db_entry']}) [in {r['id_count_in_row']}-ID row, w={r['word_occurrences']}, refs={r['sample_refs']}]")
    print("\n--- top 10 duplicate entries in exlbp.db ---")
    for r in dup_bp_rows[:10]:
        print(f"  {r['entry']}: {r['path_count']} paths ({r['used_in_name_master_count']} used) -> {r['paths']}")
    print("\n--- top 10 duplicate entries in exlbl.db ---")
    for r in dup_bl_rows[:10]:
        print(f"  {r['entry']}: {r['path_count']} paths ({r['used_in_name_master_count']} used) -> {r['paths']}")


if __name__ == "__main__":
    main()
