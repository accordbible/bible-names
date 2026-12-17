#!/usr/bin/env python3
"""Diagnostic for 24_Translation_HebrewOT_GreekNT/translators_notes/names_master.tsv

Flags every questionable row, writes flagged_rows.tsv, and prints category counts.
Run from repo root:  python3 -I 24b_names_master_issues/diagnose_names_master.py
"""
import csv, collections, sqlite3, re, os

BASE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "24_Translation_HebrewOT_GreekNT")
REF = os.path.join(BASE, "names_references", "names_english_chinese_names_latest.tsv")
MASTER = os.path.join(BASE, "translators_notes", "names_master.tsv")
MORPH = os.path.join(BASE, "morphology.sqlite")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "flagged_rows.tsv")

ISRAEL_LEX = {'יִשְׂרָאֵל', 'יְשֻׁרוּנִי', 'יִשְׁרִי', 'Ἰσραηλίτης', 'Ἰσραήλ'}
NT_VERB_LEX = {'πράσσω','ἀπειθέω','περίκειμαι','βοηθέω','ῥύομαι','μέμφομαι','λυτρόω','καταργέω'}
DOUBLED = re.compile(r'\b(\S+) \1\b')

with open(MASTER, encoding="utf-8") as f:
    master = list(csv.DictReader(f, delimiter="\t"))
with open(REF, encoding="utf-8") as f:
    latest = list(csv.DictReader(f, delimiter="\t"))
ref_abt = set(r["ABT"] for r in latest)

morph = sqlite3.connect(MORPH)
ot_db = {row[0]: row[1] for row in morph.execute(
    "SELECT Lexeme, COUNT(*) FROM morphology WHERE Book<=39 AND MorphologyCode LIKE '%nmpr%' GROUP BY Lexeme")}
nt_codes = collections.defaultdict(set)
nt_count = collections.Counter()
for row in morph.execute(
    "SELECT Lexeme, MorphologyCode FROM morphology WHERE Book>=40 AND "
    "((MorphologyCode LIKE '%-P%') OR (Lexeme!='' AND UNICODE(SUBSTR(Lexeme,1,1)) BETWEEN 913 AND 937))"):
    nt_count[row[0]] += 1
    if "-P" in row[1]:
        nt_codes[row[0]].add(row[1])
total = lambda rows: sum(int(r["count"]) for r in rows)

flags = collections.defaultdict(list)
for r in master:
    lex, en, tc = r["lexeme"], r["ABT_EN"], r["ABT_TC"]
    tag = []
    if lex == "יְהוָה":
        tag.append("A_CRITICAL_YHWH_ROW")
    if tc == "以色列" and lex not in ISRAEL_LEX:
        tag.append("B_TC_ISRAEL_CONTAMINATION")
    if en == "Israel" and lex not in ISRAEL_LEX:
        tag.append("C_EN_ISRAEL_CONTAMINATION")
    if r["testament"] == "NT" and lex in NT_VERB_LEX:
        tag.append("D_NT_NONNAME_VERB")
    elif r["testament"] == "NT" and lex not in nt_codes and lex:
        tag.append("D_NT_CAPITAL_HEURISTIC_REVIEW")
    if DOUBLED.search(en):
        tag.append("E_EN_DOUBLED_TOKEN")
    if en and en not in ref_abt:
        tag.append("F_EN_ABSENT_FROM_REFERENCE")
    if lex == "אֲדֹנָי" or lex == "שֹׁועַ":
        tag.append("G_WRONG_EN_GOD")
    if not en.strip():
        tag.append("H_EMPTY_EN")
    if not tc.strip():
        tag.append("I_EMPTY_TC")
    if tag:
        flags["|".join(tag)].append(r)

rows = []
for tag, rs in flags.items():
    for r in rs:
        rows.append((tag, r["testament"], r["lexeme"], r["count"], r["ABT_EN"], r["ABT_TC"]))
rows.sort(key=lambda x: (x[0], -int(x[3])))
rows.sort(key=lambda x: (x[0].split("|")[0], -int(x[3])))

cat_counts = collections.Counter()
for tag, _, _, n, _, _ in rows:
    for t in tag.split("|"):
        cat_counts[t] += 1
        cat_counts[t + " (wtd)"] = None
w = collections.Counter()
for tag, rs in flags.items():
    for r in rs:
        for t in set(tag.split("|")):
            w[t] += int(r["count"])
print(f"master rows: {len(master)}")
for t in sorted(cat_counts):
    if not t.endswith("(wtd)"):
        print(f"  {t:35s} rows={cat_counts[t]:5d} occurrences={w[t]}")
allsets = set()
for rs in flags.values(): allsets.update(id(r) for r in rs)
print(f"distinct flagged rows: {len(allsets)}")

with open(OUT, "w", encoding="utf-8", newline="") as f:
    wr = csv.writer(f, delimiter="\t", lineterminator="\n")
    wr.writerow(["categories", "testament", "lexeme", "count", "current_ABT_EN", "current_ABT_TC"])
    wr.writerows(rows)
print("wrote", OUT)

# reference-file upstream artifacts (affect master derivation)
doub = [r for r in latest if DOUBLED.search(r["ABT"])]
print(f"\nupstream: doubled-token rows in reference ABT column: {len(doub)}")
odd = [r for r in latest if r["ABT"] in {"LOR D", "LORD s land"} or DOUBLED.search(r["ABT"])]
samp = sorted({r["ABT"] for r in odd})
print("  distinct affected values (%d): %s ..." % (len(samp), samp[:12]))
morph.close()
