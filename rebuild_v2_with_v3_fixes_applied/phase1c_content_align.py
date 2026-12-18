#!/usr/bin/env python3
"""Phase 1c - verse-key map via whole-book Needleman-Wunsch content alignment (v4).

ref side : reference_cleaned.tsv tokens per ref verse key.
en side  : morphology per-verse name-word label sets (nmpr OT / N-*-P NT).
Monotonic strict (no repeats): match -> (i+1,j+1); skip-en free; skip-ref penalized by IDF.
Genuine many-ref-to-one-en splits are rare; they will be listed as explicit exceptions.
Outputs: verse_key_map.tsv, phase1c_report.md
"""
import csv, sqlite3, re, os, unicodedata, collections, time, math

BASE = os.path.expanduser('~/dev/LXX-Rahlfs-1935/24_Translation_HebrewOT_GreekNT')
OUT = os.path.expanduser('~/dev/LXX-Rahlfs-1935/24b_names_master_issues/rebuild_v2')
PUNCT = re.compile(r"[\[\](){};:,.!?“”\"'’‘—–\-]")

def norm_words(s):
    if not s: return []
    return [w.lower() for w in PUNCT.sub(' ', unicodedata.normalize('NFC', s)).split() if w]

print('loading ref tokens ...', flush=True)
ref_rows = list(csv.DictReader(open(f'{OUT}/reference_cleaned.tsv', encoding='utf-8'), delimiter='\t'))
ref_tok = collections.defaultdict(list)
for r in ref_rows:
    v = r['ABT'].strip()
    if not v: continue
    ref_tok[(int(r['book']), int(r['chapter']), int(r['verse']))].append(v)
print(f'  {len(ref_tok)} ref keys', flush=True)

print('loading en labels ...', flush=True)
m = sqlite3.connect(BASE + '/morphology.sqlite')
en_labels, en_label_n = {}, {}
NT_PAT = re.compile(r'^N-[A-Z]+-P')  # person names N-*-P
NT_LOC_PAT = re.compile(r'^N-[A-Z]+-L')  # proper places N-*-L
for b, c, v, code, tr, il in m.execute(
    "SELECT Book,Chapter,Verse,MorphologyCode,Translation,Interlinear FROM morphology ORDER BY Book,Chapter,Verse,WordID"):
    if b < 40:
        if not (code or '').startswith('nmpr'): continue
    else:
        if not (NT_PAT.match(code or '') or NT_LOC_PAT.match(code or '') or (code or '').endswith('-PG') or (code or '').endswith('-LG')): continue
    key = (b, c, v)
    if key in en_labels: en_labels[key].update(norm_words(tr) + norm_words(il)); en_label_n[key] += 1
    else: en_labels[key] = set(norm_words(tr) + norm_words(il)); en_label_n[key] = 1
print(f'  {len(en_labels)} en verses', flush=True)

full_verses = collections.defaultdict(list)
for b, c, v in m.execute("SELECT DISTINCT Book,Chapter,Verse FROM morphology ORDER BY Book,Chapter,Verse"):
    full_verses[b].append((c, v))

# IDF per book from ref tokens
idf = {}
tok_count = collections.Counter()
for k, ts in ref_tok.items():
    for t in ts: tok_count[(k[0], t.lower())] += 1
for (b, t), n in tok_count.items(): idf[(b, t)] = 1.0 / (1.0 + 0.25 * n)

report = []
out_rows = []
t00 = time.time()
for b in sorted(set(k[0] for k in ref_tok)):
    ref_keys = sorted((k for k in ref_tok if k[0] == b), key=lambda k: (k[1], k[2]))
    en_keys = full_verses.get(b) or []
    R, E = len(ref_keys), len(en_keys)
    if not E:
        print(f'  book {b}: NO en verses ({R} ref keys)'); continue
    toks = [ref_tok[k] for k in ref_keys]
    weights = [[idf[(b, t.lower())] for t in ts] for ts in toks]
    labcache = [en_labels.get((b,) + k, set()) for k in en_keys]
    capcache = [en_label_n.get((b,) + k, 0) for k in en_keys]

    idx_of = {k: n for n, k in enumerate(en_keys)}
    import bisect
    idpos = []
    flat = [0] * E
    _prev = -1
    for n, (c, v) in enumerate(en_keys):
        key = (c << 8) | v
        flat[n] = key if key > _prev else flat[n - 1]
        _prev = key
    for rk in ref_keys:
        want = (rk[1] << 8) | rk[2]
        ip = idx_of.get((rk[1], rk[2]))
        if ip is None:
            k = bisect.bisect_right([flat[n] for n in range(E)], want) - 1
            ip = max(0, min(k, E - 1))
        idpos.append(ip)
    IDENT_BIAS = 0.004
    REF_PEN = 0.3
    def tk_match(t, labels):
        tl = t.lower()
        if tl in labels: return 1.0
        for lb in labels:
            if len(tl) >= 4 and len(lb) >= 4 and (tl.startswith(lb) or lb.startswith(tl)):
                return 0.75
        return 0.0
    def mscore(i, j):
        s = 0.0
        for t, w in zip(toks[i], weights[i]):
            m_ = tk_match(t, labcache[j])
            s += (2.0 * m_ + (0 if m_ else -0.5)) * w
        ip = idpos[i]
        if ip is not None:
            s -= IDENT_BIAS * abs(j - ip)
        return s
    PRE = [mscore(i, j) for i in range(R) for j in (0,)]  # not used; compute lazily below
    # matrix DP
    NEG = -1e9
    f = [[NEG] * (E + 1) for _ in range(R + 1)]
    f[R][E] = 0.0
    for i in range(R, -1, -1):
        row = f[i]
        for j in range(E - 1, -1, -1) if i <= R else ():
            if i == R:
                row[j] = 0.0  # no refs left: skip all remaining en, free
                continue
            m_ = mscore(i, j) + f[i + 1][j + 1]
            rp = mscore(i, j) + REF_PEN + f[i + 1][j]        # repeat onto same en verse (split)
            se = row[j + 1]                       # skip-en free
            sr = f[i + 1][j] - 60.0 * sum(weights[i])   # skip-ref last resort
            best = m_
            if rp > best: best = rp
            if se > best: best = se
            if sr > best: best = sr
            row[j] = best
    res, i, j = [], 0, 0
    used_at = {}
    while i < R and j < E:
        m_ = mscore(i, j) + f[i + 1][j + 1]
        rp = mscore(i, j) + REF_PEN + f[i + 1][j]
        se = f[i][j + 1]
        sr = f[i + 1][j] - 60.0 * sum(weights[i])
        cap = max(en_label_n.get((b,) + en_keys[j], 0), 1)
        used_here = used_at.get(j, 0)
        can_match = (used_here + len(toks[i]) <= cap + 1) or en_keys[j] not in used_at
        if can_match and abs(f[i][j] - m_) < 1e-9:
            res.append((ref_keys[i], en_keys[j], mscore(i, j), 'match'))
            i += 1; j += 1
        elif can_match and abs(f[i][j] - rp) < 1e-9:
            res.append((ref_keys[i], en_keys[j], mscore(i, j), 'repeat'))
            used_at[j] = used_here + len(toks[i])
            i += 1
        elif abs(f[i][j] - se) < 1e-9:
            j += 1
        else:
            res.append((ref_keys[i], None, 0.0, 'unmatch'))
            i += 1
    if i < R:
        for k in ref_keys[i:]:
            res.append((k, None, 0.0, 'unmatch'))
    nsh = 0
    for (rk, ek, sc, kind) in res:
        if ek is None:
            out_rows.append([rk[0], rk[1], rk[2], -1, -1, -1, 'UNMATCHED', 0.0])
            report.append(f'  book {b} UNMATCHED ref {rk[1]}:{rk[2]} tokens={ref_tok[rk]}')
            continue
        shifted = (rk[1], rk[2]) != (ek[0], ek[1])
        nsh += shifted
        out_rows.append([rk[0], rk[1], rk[2], b, ek[0], ek[1], 'shift' if shifted else 'identity', round(sc, 3)])
        if shifted and sc >= 0.5:
            report.append(f'  book {b} shift ref {rk[1]}:{rk[2]} -> en {ek[0]}:{ek[1]} score={sc:.2f} tokens={ref_tok[rk]}')
    print(f'  book {b}: R={R} E={E} matched={len(res)-sum(1 for x in res if x[1] is None)} shifted={nsh} @{time.time()-t00:.0f}s', flush=True)

# --- post-pass: unstack repeat-cascades beyond en-name-word capacity ---
print('post-pass: unstacking cascades ...', flush=True)
enkeys_in_grid = set(full_verses_flat := set())
for b2, lst in full_verses.items():
    for kv in lst:
        enkeys_in_grid.add((b2,) + kv)
grouped = collections.defaultdict(list)
for row in out_rows:
    grouped[(row[3], row[4], row[5])].append(row)
nun = 0
for gk, rows_ in grouped.items():
    if len(rows_) <= 1: continue
    cap_ = en_label_n.get(gk, 0)
    tot = sum(ref_tok_len := len(ref_tok[(rows_[0][0], rows_[0][1], rows_[0][2])]) if False else 0 for rr in rows_)
    tot = sum(len(ref_tok[(r[0], r[1], r[2])]) for r in rows_)
    if tot <= cap_ + 1: continue
    best = max(rows_, key=lambda r: float(r[7]))
    for r in rows_:
        if r is best: continue
        rkey = (r[0], r[1], r[2])
        if rkey in enkeys_in_grid:
            r[3], r[4], r[5], r[6] = r[0], r[1], r[2], 'identity'
        else:
            r[6] = 'shift-kept'
        nun += 1
print(f'  collapsed {nun} stacked rows to identity/kept', flush=True)

with open(f'{OUT}/verse_key_map.tsv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, delimiter='\t')
    w.writerow(['refbook', 'refch', 'refvs', 'enbook', 'ench', 'envs', 'method', 'score'])
    w.writerows(out_rows)
nu = sum(1 for r in out_rows if r[6] == 'UNMATCHED')
print(f'DONE rows={len(out_rows)} unmatched={nu} @{time.time()-t00:.0f}s')
with open(f'{OUT}/phase1c_report.md', 'w', encoding='utf-8') as fh:
    fh.write('# Phase 1c content-DP alignment notes\n\n## Non-identity with score>=0.5 (likely REAL shifts)\n```\n')
    fh.write('\n'.join(report) + '\n```\n')
