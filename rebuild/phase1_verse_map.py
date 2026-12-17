#!/usr/bin/env python3
"""Phase 1 v2 — verse-key map: BHS/MT (reference file) -> English (morphology).

Anchors = ref key where (counts equal) AND (ref token labels overlap the en verse's
own nmpr word renderings). Gaps between consecutive anchors are filled with a small
monotonic DP over ALL en verse keys (many-to-one chunks allowed; en keys optional).
Every ref key must map (en keys are reusable).

Output: verse_key_map.tsv, phase1_report.md
Run: python3 -I phase1_verse_map.py
"""
import csv, sqlite3, collections, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.normpath(os.path.join(HERE, os.pardir, os.pardir, "24_Translation_HebrewOT_GreekNT"))

with open(os.path.join(HERE, "reference_cleaned.tsv"), encoding="utf-8") as f:
    ref_rows = list(csv.DictReader(f, delimiter="\t"))
ref_counts = collections.Counter((int(r["book"]), int(r["chapter"]), int(r["verse"])) for r in ref_rows)
ref_tokens = collections.defaultdict(set)
for r in ref_rows:
    if r["ABT"].strip():
        ref_tokens[(int(r["book"]), int(r["chapter"]), int(r["verse"]))].add(r["ABT"].strip())

morph = sqlite3.connect(os.path.join(BASE, "morphology.sqlite"))
en_verses = collections.defaultdict(list)
for b, c, v in morph.execute("SELECT DISTINCT Book, Chapter, Verse FROM morphology ORDER BY Book, Chapter, Verse"):
    en_verses[b].append((c, v))
en_set = {b: set(en_verses[b]) for b in en_verses}
en_nmpr = collections.Counter()
en_labels = collections.defaultdict(set)   # words for nmpr verses
q = morph.execute("SELECT Book,Chapter,Verse,Word,Translation,Interlinear,Gloss FROM morphology "
                  "WHERE Book<=39 AND MorphologyCode LIKE '%nmpr%'")
for b, c, v, word, trans, inter, gloss in q:
    en_nmpr[(b, c, v)] += 1
    for s in (trans, inter, gloss):
        if s:
            en_labels[(b, c, v)].add(s.strip())
morph.close()

WB_PUNCT = re.compile(r"[^A-Za-z]")
def norm(s):
    s = re.sub(r"[’']", "", s)
    s = WB_PUNCT.sub(" ", s)
    return [w.lower() for w in s.split() if w]


def overlap_count(ref_labels, en_label_set):
    ens = set()
    for s in en_label_set:
        ens.update(norm(s))
    hits = 0
    refw = set()
    for t in ref_labels:
        refw.update(norm(t))
    for w in refw:
        if w in ens:
            hits += 1
    return hits


def fill_gap(b, ref_gap, en_gap, cost, logtag, out, log):
    R, E = len(ref_gap), len(en_gap)
    if R == 0:
        return 0
    if E == 0:  # ref keys with literally no en verse left in range -> map tail onto last en key (BHS overflow, rare)
        log.append((logtag, ref_gap, [], f"{R} keys beyond en range -> dropped for review"))
        return R
    NEG = -10 ** 9
    dp = [[NEG] * (E + 1) for _ in range(R + 1)]
    bk = [[None] * (E + 1) for _ in range(R + 1)]
    dp[0] = [0] * (E + 1)
    for i in range(1, R + 1):
        for j in range(1, E + 1):
            skip = dp[i][j - 1]
            take = dp[i - 1][j] + cost(ref_gap[i - 1], en_gap[j - 1])
            if skip >= take and skip > NEG:
                dp[i][j] = skip; bk[i][j] = ("skip",)
            elif take > NEG:
                dp[i][j] = take; bk[i][j] = ("take",)
            else:
                dp[i][j] = NEG
    if dp[R][E] == NEG:
        log.append((logtag, ref_gap, en_gap, "DP FAILED"))
        return R
    i, j = R, E
    n = 0
    while i > 0:
        mv = bk[i][j]
        if mv[0] == "skip":
            j -= 1
        else:
            out[ref_gap[i - 1]] = en_gap[j - 1]
            n += 1; i -= 1
    log.append((logtag, ref_gap[:8], en_gap[:8], f"ok {n}"))
    return 0


mapping = {}
rep = []
gapplog = []
dropped = collections.Counter()
for b in sorted(en_verses):
    ref_b = sorted((c, v) for (bb, c, v) in ref_counts if bb == b)
    en = en_verses[b]
    m = {}
    if b < 40:
        # anchors
        anchors = []
        for k in ref_b:
            en_n = en_nmpr.get((b, k[0], k[1]), 0)
            if k in en_set[b] and ref_counts[(b, k[0], k[1])] == en_n:
                ov = overlap_count(ref_tokens.get((b, k[0], k[1]), set()), en_labels.get((b, k[0], k[1]), set()))
                if ov >= 1:
                    anchors.append((k, k))
        # monotonic filter (both sides strictly increasing)
        mono = []
        plast = -1
        for k, e in anchors:
            score = e[0] * 1000 + e[1]
            if score > plast:
                mono.append((k, e)); plast = score
        anchors = mono
        for k, e in anchors:
            m[k] = e
        def cost(rk, ek):
            return 10 - min(20, abs(ref_counts[(b, rk[0], rk[1])] - en_nmpr.get((b, ek[0], ek[1]), 0)))
        prev_r = prev_e = None
        for k, e in anchors:
            if prev_r is None:
                rg = [kk for kk in ref_b if kk < k]
                eg = [ee for ee in en if ee < e]
                if rg:
                    dropped[b] += fill_gap(b, rg, eg, cost, f"head b{b}", m, gapplog)
            else:
                rg = [kk for kk in ref_b if prev_r < kk < k]
                eg = [ee for ee in en if prev_e < ee < e]
                if rg:
                    dropped[b] += fill_gap(b, rg, eg, cost, f"gap@{k} b{b}", m, gapplog)
            prev_r, prev_e = k, e
        if not anchors:
            fill_gap(b, list(ref_b), list(en), cost, f"whole b{b}", m, gapplog)
        else:
            rg = [kk for kk in ref_b if kk > prev_r]
            eg = [ee for ee in en if ee > prev_e]
            if rg:
                dropped[b] += fill_gap(b, rg, eg, cost, f"tail b{b} @{prev_r}", m, gapplog)
        mapping[b] = m
        agree = sum(1 for k, e in m.items() if ref_counts[(b, k[0], k[1])] == en_nmpr.get((b, e[0], e[1]), 0))
        ident = sum(1 for k in m if m[k] in [(k[0], k[1])] or m[k] == (k[0], k[1]))
        rep.append(f"| {b:2d} | {len(ref_b)} | {len(m)} | anchors {len(anchors)} ({ident} identity) | count-agree {agree} ({agree/max(1,len(m)):.0%}) | dropped {dropped[b]} |")
    else:
        ess = en_set[b]
        for k in ref_b:
            m[k] = k if k in ess else None
        mapping[b] = m
        bad = [k for k, v in m.items() if v is None]
        rep.append(f"| {b:2d} | {len(ref_b)} | identity | - | unmatched {len(bad)} {bad[:3]} |")

with open(os.path.join(HERE, "verse_key_map.tsv"), "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, delimiter="\t", lineterminator="\n")
    w.writerow(["book", "bhs_ch", "bhs_v", "en_ch", "en_v"])
    for b in sorted(mapping):
        for k, e in sorted(mapping[b].items()):
            if e is None:
                continue
            w.writerow([b, k[0], k[1], e[0], e[1]])

with open(os.path.join(HERE, "phase1_report.md"), "w", encoding="utf-8") as f:
    f.write("# Phase 1 report v2 — label-verified anchors + monotonic gap-fill\n\n")
    f.write("| book | ref keys | mapped | | count-agree | dropped |\n|---|---|---|---|---|---|\n")
    for line in rep:
        f.write(line + "\n")
    f.write("\n## Gap fills needing review\n\n")
    for g in gapplog:
        if "beyond en range" in g[3] or "FAILED" in g[3]:
            f.write(f"- {g}\n")
print("\n".join(rep))
