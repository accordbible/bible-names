#!/usr/bin/env python3
"""Phase 0 — reference-file cleanup + indexes2 reconciliation.

Outputs (in this directory):
  reference_cleaned.tsv   cleaned copy of names_english_chinese_names_latest.tsv (original untouched)
  index2_refs_per_verse.tsv   ordered person/place refs per verse from indexes2.sqlite (id, EN label, TC label)
  index2_label_dicts.tsv  per-id EN label + TC label (from exlbp/exlbl + _tc twins)
  phase0_report.md        reconciliation statistics

Run:  python3 -I phase0_cleanup_and_reconcile.py
"""
import csv, sqlite3, re, collections, os

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.normpath(os.path.join(HERE, os.pardir, os.pardir, "24_Translation_HebrewOT_GreekNT"))
REF = os.path.join(BASE, "names_references", "names_english_chinese_names_latest.tsv")
IDX = os.path.expanduser("~/biblemate/data/indexes2.sqlite")

# ---------------- load reference file ----------------
with open(REF, encoding="utf-8") as f:
    rows = list(csv.DictReader(f, delimiter="\t"))
print(f"reference rows: {len(rows)}")

# cleanup pass
DOUBLED = re.compile(r"\b(\S+) \1\b")
fix = collections.Counter()
cleaned = []
for r in rows:
    r = dict(r)
    en = r["ABT"]
    d = DOUBLED.search(en)
    if d:
        en = DOUBLED.sub(lambda mm: mm.group(1), en)
        fix["doubled"] += 1
    if en == "LOR D":
        en = "LORD"; fix["LOR D"] += 1
    elif "LORD s land" in en:
        en = en.replace("LORD s land", "LORD's land"); fix["LORD s land"] += 1
    if en != r["ABT"]:
        r["ABT"] = en
    cleaned.append(r)
out = os.path.join(HERE, "reference_cleaned.tsv")
with open(out, "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(cleaned[0].keys()), delimiter="\t", lineterminator="\n")
    w.writeheader(); w.writerows(cleaned)
print("cleanup fixes:", dict(fix), "-> wrote", out)

# ---------------- parse indexes2 ----------------
RX = re.compile(r"exlb([lp])\(\'([A-Z]+[0-9]+)\'\)\"?>(?:<i><sup>([^<]*)</sup></i>)?([^<]*)")
con = sqlite3.connect(IDX)
per_verse = collections.defaultdict(list)   # (b,c,v) -> [(side,id,en_label)]
labels_en = {}                              # (kind,id) -> en label (first)
labels_tc = {}                              # (kind,id) -> tc label
for t in ("exlbl", "exlbp"):
    for b, c, v, info in con.execute(f"SELECT Book,Chapter,Verse,Information FROM {t}"):
        for mm in RX.finditer(info):
            kind, i, lab = ("place" if t == "exlbl" else "person"), mm.group(2), mm.group(4).strip()
            per_verse[(b, c, v)].append(((kind, i), lab, mm.group(3) or ""))
            labels_en.setdefault((kind, i), lab)
    for b, c, v, info in con.execute(f"SELECT Book,Chapter,Verse,Information FROM {t}_tc"):
        labels_tc.update({(("place" if t == "exlbl" else "person"), i): lab
                          for _, i, _, lab in RX.findall(info) if lab})
with open(os.path.join(HERE, "index2_refs_per_verse.tsv"), "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, delimiter="\t", lineterminator="\n")
    w.writerow(["book", "chapter", "verse", "seq", "kind", "id", "evidence_mark", "en_label", "tc_label"])
    n = 0
    for k in sorted(per_verse):
        for seq, ((kind, i), lab, mark) in enumerate(per_verse[k], 1):
            w.writerow([k[0], k[1], k[2], seq, kind, i, mark, lab, labels_tc.get((kind, i), "")])
            n += 1
print(f"index2 ordered refs written: {n} over {len(per_verse)} verses")

with open(os.path.join(HERE, "index2_label_dicts.tsv"), "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, delimiter="\t", lineterminator="\n")
    w.writerow(["kind", "id", "en_label", "tc_label"])
    kinds = {"l": "place", "p": "person"}
    for i in list(labels_en):
        w.writerow([i[0], i[1], labels_en[i], labels_tc.get(i, "")])
print("distinct index ids:", len(labels_en))
con.close()

# ---------------- reconciliation ref rows <-> index refs ----------------
verses = collections.defaultdict(list)  # (b,c,v) -> [ref row idx]
for idx, r in enumerate(cleaned):
    verses[(int(r["book"]), int(r["chapter"]), int(r["verse"]))].append(idx)
stats = collections.Counter()
byid = collections.Counter()
for k, idxs in verses.items():
    ic = per_verse.get(k, [])
    if len(idxs) == len(ic):
        stats["verse_rows_eq_index_refs"] += 1
    # per row: does its exlb_id match an index id in the verse?
    iids = [i for (kind, i), lab, mark in ic]
    for idx in idxs:
        r = cleaned[idx]
        sid = r["exlb_id"]
        byid[sid] += 1
        if sid in iids:
            if sid[0] == "B" and sid[1] == "P":
                stats["row_id_is_person_id"] += 1
            elif sid[0] == "B" and sid[1] == "L":
                stats["row_id_is_place_id"] += 1
        else:
            stats["row_id_not_in_same_verse_index"] += 1
    stats["verses"] += 1
print("reconciliation:", dict(stats))
print("distinct exlb_id values in reference:", len(byid), "| top:", byid.most_common(5))

# index2 versification probe: does it use BHS-style keys?
probe = {(1, 32, 33), (3, 5, 20), (2, 7, 26), (29, 3, 1), (34, 2, 1)}
hits = [k for k in probe if k in per_verse]
print("index2 BHS-style keys present (of 5 probes):", hits)

# label sanity: how often row EN cells match index2 EN label (sample)
import random
random.seed(7)
agree = dis = 0
for r in random.sample(cleaned, 4000):
    k = (int(r["book"]), int(r["chapter"]), int(r["verse"]))
    lab = None
    for (kind, i), l, mark in per_verse.get(k, []):
        if i == r["exlb_id"]:
            lab = l; break
    if lab is None:
        continue
    cell = r["exlb"].strip()
    if cell == lab or cell.split("|")[0] == lab.split("|")[0]:
        agree += 1
    else:
        dis += 1
print(f"row exlb cell vs index2 EN label: agree {agree} / differ {dis} (of sampled with id hit)")

with open(os.path.join(HERE, "phase0_report.md"), "w", encoding="utf-8") as f:
    f.write("# Phase 0 report\n\n")
    f.write(f"- reference rows: {len(rows)}; cleanup fixes: {dict(fix)}\n")
    f.write(f"- index2 ordered refs: {n} over {len(per_verse)} verses; distinct ids: {len(labels_en)}\n")
    f.write(f"- reconciliation: {dict(stats)}\n")
    f.write(f"- index2 BHS-style keys present: {hits}\n")
    f.write(f"- row exlb cell vs index2 label: agree {agree}/differ {dis}\n")
print("wrote phase0_report.md")
