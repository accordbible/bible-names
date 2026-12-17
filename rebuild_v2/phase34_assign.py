#!/usr/bin/env python3
"""Phase 3 (English) + Phase 4 (Chinese) — word-level name resolution.

Per verse: NW alignment of ref tokens (each with exlb id + row TC) against spine name words
(same construction as phase2). English priority:
  1. divine glossary override (24 glossary; pair rule Lord GOD via rendering check)
  2. attached BSB token (positional/identity evidence)
  3. 22-file lexeme default (Tier B), then word's own BSB rendering (Tier B)
Chinese priority: attached row rcuv2011t (word-level) > lexeme TC seed (majority of attached rows)
  > index2 per-id TC label (non-divine) > divine glossary > Tier C.
Outputs: word_name_map.tsv, leftover_ref_tokens.tsv, phase34_stats.md
"""
import csv, sqlite3, re, os, unicodedata, collections, time, unicodedata as ud

BASE = os.path.expanduser('~/dev/LXX-Rahlfs-1935/24_Translation_HebrewOT_GreekNT')
OUT = os.path.expanduser('~/dev/LXX-Rahlfs-1935/24b_names_master_issues/rebuild_v2')
N22 = os.path.expanduser('~/dev/LXX-Rahlfs-1935/22_Translation_HebrewOT_GreekNT/translators_notes/names.tsv')
GLOSS = os.path.expanduser('~/dev/LXX-Rahlfs-1935/24_Translation_HebrewOT_GreekNT/translators_notes/glossary.tsv')
IDX2_LABELS = f'{OUT}/index2_label_dicts.tsv'
t0 = time.time()
PUNCT = re.compile(r"[\[\](){};:,.!?“”\"'’‘—–\-]")
def strip_niq(s):
    return ''.join(ch for ch in ud.normalize('NFC', s or '') if not (0x0591 <= ord(ch) <= 0x05C7))
def norm(s):
    return [w.lower() for w in PUNCT.sub(' ', ud.normalize('NFC', s or '')).split() if w]
def tk_match(t, labels):
    tl = t.lower()
    if tl in labels: return 1.0
    for lb in labels:
        if len(tl) >= 4 and len(lb) >= 4 and (tl.startswith(lb) or lb.startswith(tl)): return 0.75
    return 0.0

# ---------- inputs ----------
k22 = {r['lexeme'].strip(): r for r in csv.DictReader(open(N22, encoding='utf-8'), delimiter='\t')}
gloss = {r['lexeme'].strip(): (r['ABT_EN'], r['ABT_TC']) for r in csv.DictReader(open(GLOSS, encoding='utf-8'), delimiter='\t')}
IDIV = {r['id']: (r.get('en_label') or '', r.get('tc_label') or '', r.get('kind') or '') for r in csv.DictReader(open(IDX2_LABELS, encoding='utf-8'), delimiter='\t')}
# reverse index: normalized EN label -> {tc: set(ids)}  (identity fallback for ref-file scope gaps)
def norm_lbl(s):
    return re.sub(r'[^a-z0-9]', '', s.lower())
LBL2 = collections.defaultdict(lambda: collections.defaultdict(set))
for _id, (le, lt, kd) in IDIV.items():
    if le and lt:
        for part in le.split('/'):
            nz = norm_lbl(part)
            if nz:
                LBL2[nz][lt.strip()].add(_id)
# per-verse index2 refs (BHS coords) + reverse verse map en->ref
REFS_V = collections.defaultdict(list)
for r in csv.DictReader(open(f'{OUT}/index2_refs_per_verse.tsv', encoding='utf-8'), delimiter='\t'):
    REFS_V[(int(r['book']), int(r['chapter']), int(r['verse']))].append(r['id'] + '|' + r['en_label'] + '|' + r['tc_label'])
NT_EXTRA_PERSON = {'Λευΐτης', 'Νεφθαλείμ', 'Ἑβραῖος', 'Ἰσραηλίτης'}  # in morphology, absent from 22 -> person per plan Q2 note
# systematic index2 spelling variants (Kirjath vs Kiriath; each verified in index2_label_dicts.tsv)
ALIAS_NORM = {'kiriathjearim': 'kirjathjearim', 'kiriatharim': 'kirjathjearim',
              'kiriatharba': 'kirjatharba', 'kiriathsepher': 'kirjathsepher',
              'kiriathsannah': 'kirjathsannah', 'kiriathhuzoth': 'kirjathhuzoth',
              'kiriathaim': 'kirjathaim', 'kiriathbaal': 'kirjathbaal'}
# hand-seeded TC, ONLY traced to ref-file evidence; empty = rely on index2/seed only.
# γέεννα/Γαλιλαῖος stay unseeded deliberately: 22 status=provisional ("confirm spelling") -> Phase 6 review.
HAND_TC = {}
vmap = {}
for r in csv.DictReader(open(f'{OUT}/verse_key_map.tsv', encoding='utf-8'), delimiter='\t'):
    if r['enbook'] != '-1':
        vmap[(int(r['refbook']), int(r['refch']), int(r['refvs']))] = (int(r['enbook']), int(r['ench']), int(r['envs']))
ref_rows = [r for r in csv.DictReader(open(f'{OUT}/reference_cleaned.tsv', encoding='utf-8'), delimiter='\t') if r['ABT'].strip()]
print(f'inputs: 22={len(k22)} gloss={len(gloss)} vmap={len(vmap)} refrows={len(ref_rows)}', flush=True)
EN2REF = {}
for rk, ek in vmap.items():
    EN2REF.setdefault(ek, rk)

# divine set (in-spine lexemes)
DIVINE_GLOSS = {'יְהוָה': 'LORD', 'אֲדֹנָי': 'Lord'}
TC_DIVINE = {'יְהוָה': '上主', 'אֲדֹנָי': '主'}

# ---------- spine rebuild (same construction as phase2) ----------
m = sqlite3.connect(BASE + '/morphology.sqlite')
NT_PAT = re.compile(r'^N-[A-Z]+-[PLT]')
words = []   # dict rows
for b, c, v, wid, cid, w, lex, code, tr, il in m.execute(
    "SELECT Book,Chapter,Verse,WordID,ClauseID,Word,Lexeme,MorphologyCode,Translation,Interlinear FROM morphology ORDER BY Book,Chapter,Verse,WordID"):
    code = code or ''
    is_name = code.startswith('nmpr') if b < 40 else bool(NT_PAT.match(code))
    if is_name and code != 'N-NSN-LI':
        words.append({'b': b, 'c': c, 'v': v, 'wid': wid, 'cid': cid, 'w': w, 'lex': lex, 'code': code,
                      'tr': tr or '', 'il': il or '', 'render': set(norm(tr)) | set(norm(il)), 'src': 'code'})
code_idx = {(d['b'], d['c'], d['v'], d['wid']): i for i, d in enumerate(words)}
# curated additions (phase2 logic)
TEST = {'hebrew': 'OT', 'greek': 'NT'}
alllex = collections.defaultdict(list)
for b, c, v, wid, wtxt, lex, code, tr, il in m.execute(
    "SELECT Book,Chapter,Verse,WordID,Word,Lexeme,MorphologyCode,Translation,Interlinear FROM morphology ORDER BY Book,Chapter,Verse,WordID"):
    kk = strip_niq(lex or '').strip()
    alllex[kk].append((b, c, v, wid, wtxt, code, set(norm(tr)) | set(norm(il))))
have = set(code_idx.keys())
lex_of = collections.defaultdict(list)
for i, d in enumerate(words):
    lex_of[strip_niq(d['lex']).strip()].append(i)
ncur = 0
for lx22, r22 in k22.items():
    if TEST.get(r22['testament'], 'OT') != 'OT': continue
    kk = strip_niq(lx22).strip()
    lst = alllex.get(kk, [])
    if not lst: continue
    en_parts = [p for p in re.split(r'[\s/]+', (r22['english'] or '').lower()) if p]
    if not en_parts: continue
    # fetch word text for curated rows
    wtxt_map = {}
    for (b, c, v, wid, wtxt, code, lbls) in lst:
        wtxt_map[(b, c, v, wid)] = wtxt
    for (b, c, v, wid, wtxt, code, lbls) in lst:
        if code.startswith('nmpr') or (b, c, v, wid) in have: continue
        if not any(et in lbls or (len(et) >= 5 and any(lb.startswith(et) for lb in lbls)) for et in en_parts): continue
        cid2 = ''
        words.append({'b': b, 'c': c, 'v': v, 'wid': wid, 'cid': cid2, 'w': wtxt, 'lex': lx22, 'code': code,
                      'tr': '', 'il': '', 'render': set(lbls), 'src': 'curated'})
        have.add((b, c, v, wid)); ncur += 1
print(f'spine rebuilt: {len(words)} words (+{ncur} curated) @{time.time()-t0:.0f}s', flush=True)
# v2: NT name-bearing adjectives (plan Q2 deferred follow-up) — curated includes from v2_nt_adjectives.tsv
nv2 = 0
for r in csv.DictReader(open(f'{OUT}/v2_nt_adjectives.tsv', encoding='utf-8'), delimiter='\t'):
    if r['action'] != 'include':
        continue
    lex = r['lexeme'].strip()
    for (b, c, v, wid, wtxt, code, lbls) in alllex.get(lex, []):
        if (b, c, v, wid) in have:
            continue
        if not code.startswith('A-'):
            continue
        words.append({'b': b, 'c': c, 'v': v, 'wid': wid, 'cid': '', 'w': wtxt, 'lex': lex, 'code': code,
                      'tr': '', 'il': '', 'render': set(lbls), 'src': 'curated'})
        have.add((b, c, v, wid)); lex_of[lex].append(len(words) - 1); nv2 += 1
print(f'v2 NT-adjective rows added: {nv2}', flush=True)
# order words within verse by wid
wpos = collections.defaultdict(list)
for i, d in enumerate(words):
    wpos[(d['b'], d['c'], d['v'])].append(i)
for k in wpos: wpos[k].sort(key=lambda i: (words[i]['wid']))

# 22 defaults keyed by stripped lexeme
k22s = {strip_niq(k).strip(): r for k, r in k22.items()}
# strip-collision handling: niqqud-stripping can merge distinct lexemes (e.g.
# שְׁלֹמֹה Solomon and שַׂלְמָה Salma both -> 'שלמה'); keep all and disambiguate by
# nearest BSB rendering below.
k22m = collections.defaultdict(list)
for _k, _r in k22.items():
    k22m[strip_niq(_k).strip()].append((_k, _r))
def r22_pick(lex_s, d=None):
    cands = k22m.get(lex_s) or []
    if len(cands) == 1:
        return cands[0][1]
    if not cands:
        return None
    render = ' '.join([d.get('tr', '') + ' ' + d.get('il', ''), d.get('tok', '')]).upper()
    for k, r in cands:
        en = (r['english'] or '').strip().upper()
        if en and en in render:
            return r
    return max(cands, key=lambda kr: int(kr[1]['count'] or 0))[1]
kind_type = {'person': 'person', 'place': 'place', 'gentilic': 'person', 'title': 'person'}

# ---------- ref tokens per verse ----------
toks_of = collections.defaultdict(list)  # en key -> list of dict
for r in ref_rows:
    rk = (int(r['book']), int(r['chapter']), int(r['verse']))
    ek = vmap.get(rk)
    if not ek: continue
    ids = [t for t in (r['exlb_id'] or '').replace(' ', '').split(',') if t]
    parts = [p.strip() for p in re.split(r'[,\s]+', r['ABT'].strip()) if p.strip()]
    tc_cell = (r['rcuv2011t'].strip() or r['cu1995t'].strip())  # 和修本-first, 和合本 fallback
    tc_parts = re.split(r'[、，,;；\s]+', tc_cell) if len(parts) > 1 else [tc_cell]
    tc_parts = [p for p in tc_parts if p]
    for n, p in enumerate(parts):
        toks_of[ek].append({'tok': p, 'ids': ids, 'tc': (tc_parts[n] if n < len(tc_parts) and len(tc_parts) == len(parts) else tc_cell), 'row': r})
print(f'tokens: {sum(len(x) for x in toks_of.values())} over {len(toks_of)} en verses', flush=True)

# ---------- per-verse assignment (NW, monotonic, both-side repeats) ----------
def solve_verse(vk, tks):
    W = [wpos[vk][i] for i in range(len(wpos[vk]))] if vk in wpos else []
    T = list(range(len(tks)))
    nl, nw = len(tks), len(W)
    if nl == 0 or nw == 0:
        return [], T, W
    # score(i_tok, j_word) = token-vs-word renderings match (+ id type agreement small boost)
    def sc(i, j):
        d = words[W[j]]; t = tks[i]
        s = tk_match(t['tok'], d['render'])
        if s > 0 and t['ids']:
            # type agreement: BP ids fit person-ish words, BL fit place-ish? unknown per word here; mild boost if id label token matches too
            for x in t['ids']:
                le = IDIV.get(x, ('', '', ''))[0]
                if le and tk_match(le, d['render']) > 0:
                    s += 0.1
                    break
        return s
    # NW with: match, skip-token, repeat-token, skip-word, repeat-word
    NEG = -1e9
    f = [[[NEG] * (nw + 1) for _ in range(nl + 1)] for _ in range(2)]
    SK_T, SK_W, REP = -0.2, -0.2, -0.3
    cur, nxt = 0, 1
    # f[il][iw] with il layer flip
    for il in (0, 1):
        for iw in range(nw + 1): f[il][iw][nw] = 0.0  # tokens done: default
    f[nl % 2][0] = None
    # simpler DP over (il, iw): il layering unnecessary; allow repeat via state (il, iw, last)
    # -> approximate small instances with greedy below instead.
    return None

FUNC_TOK = {'of', 'the', 'and', 'a', 'to', 'in', 'for', 'with', 'from', 'by', 'on', 'at', 'their', 'his', 'her'}
# for EN assignment, bare tokens that can only be connectives (no legitimate name in the set)
FUNC_TOK_EN = {'of', 'the', 'and', 'a', 'an', 'to', 'in', 'on', 'for', 'with', 'from', 'by', 'at'}
def greedy_solve(vk, tks):
    """greedy monotonic assignment: tokens in ref order, words in word order."""
    W = wpos.get(vk, [])
    if not W or not tks:
        return [], [], W, tks
    pairs = []
    ti = 0
    j = 0   # word pointer (index into W)
    prev_j = -1
    used = set()
    while ti < len(tks) and j < len(W):
        t = tks[ti]
        best, bestj = 0.0, -1
        for jj in range(j, min(j + 6, len(W))):
            if W[jj] in used: continue
            s = tk_match(t['tok'], words[W[jj]]['render'])
            if t['tok'].strip(' ,.;:!?\'"').lower() in FUNC_TOK:
                s -= 0.6
            if t['ids'] and s > 0:
                for x in t['ids']:
                    le = IDIV.get(x, ('', '', ''))[0]
                    if le and tk_match(le, words[W[jj]]['render']) > 0: s += 0.2; break
            if s > best: best, bestj = s, jj
        if bestj >= 0 and best > 0:
            pairs.append((ti, W[bestj], best))  # store GLOBAL word index
            used.add(W[bestj])
            j = bestj + (0 if False else 1)
            prev_j = j
            ti += 1
        else:
            ti += 1  # unmatched token (leftover)
    # tokens = len(tks); unmatched tokens left as-is; unmatched words = W minus used
    unmatched_words = [jj for jj in W if jj not in used]
    return pairs, [t for t in range(len(tks)) if t not in {p[0] for p in pairs}], unmatched_words, []

# run per verse
rows_out = []
leftover = collections.Counter()
n_toks = 0
conf_cnt = collections.Counter()
lex_TC = collections.defaultdict(collections.Counter)
assign_word_toks = collections.defaultdict(list)
for vk in sorted(toks_of):
    tks = toks_of[vk]
    n_toks += len(tks)
    pairs, un_t, un_w, _ = greedy_solve(vk, tks)
    for (ti, jj, s) in pairs:
        d = words[jj]; t = tks[ti]
        d['tok'] = t['tok']; d['tc'] = t['tc']; d['ids'] = t['ids']; d['match'] = s
        assign_word_toks[(d['b'], d['c'], d['v'], d['wid'])].append((ti, s))
    for t_i in [ti for ti in range(len(tks)) if ti not in {p[0] for p in pairs}]:
        leftover[tks[t_i]['tok']] += 1
print(f'assignment done @{time.time()-t0:.0f}s; leftover tokens: {sum(leftover.values())} distinct {len(leftover)}', flush=True)

# divine overrides + TC seeds
for d in words:
    lex_s = strip_niq(d['lex']).strip()
    d['divine'] = lex_s in {strip_niq(x) for x in DIVINE_GLOSS}
# TC seed per lexeme from attached rows
for d in words:
    if strip_niq(d['lex']).strip() == 'יה':
        d['divine'] = True  # Jah, user-confirmed 2026-12-17 (LORD/上主)
for d in words:
    if 'tok' in d and d.get('tc'):
        lex_TC[strip_niq(d['lex']).strip()][d['tc']] += 1
TC_seed = {l: c.most_common(1)[0][0] for l, c in lex_TC.items() if c}

# ---------- build output rows ----------
def en_for(d):
    lex_s = strip_niq(d['lex']).strip()
    if lex_s == 'יה':  # Jah — glossary lacks it; align with יהוה (LORD/上主), flagged for review
        return ('LORD', 'divine-jah')
    # 1. divine override
    if lex_s in {strip_niq(x) for x in DIVINE_GLOSS}:
        key = 'יְהוָה' if strip_niq(d['lex']).strip() == 'יהוה' else 'אֲדֹנָי'
        if d['lex'] and 'יְהוָה' in d['lex'] or 'יהו' in d['lex']:
            # pair rule: rendering GOD / Lord GOD
            r = (d['tr'] + ' ' + d['il'] + ' ' + d.get('tok', '')).upper()
            if 'GOD' in r and 'LORD' not in r.replace('GOD', ''):
                return ('GOD', 'divine-pair')
        return ((DIVINE_GLOSS.get(key) or 'LORD'), 'divine-glossary')
    # 2. attached BSB token (bare function-word tokens like 'of'/'to'/'
    #    "To Timothy"/"of Solomon" cell splits would pollute EN -> demote to 22 default)
    if 'tok' in d and d['tok'].strip(' ,.;:!?\'\"').lower() not in FUNC_TOK_EN:
        return (d['tok'], 'bsb-token')
    # 3. 22 default
    r22 = r22_pick(lex_s, d)
    if r22 and r22['english']:
        return (r22['english'], 'default-22')
    # 4. own BSB rendering (heuristic: first capitalized multi-word piece?)
    if d['tr']:
        cand = d['tr'].strip(' ,;:[]')
        if cand:
            return (cand, 'rendering')
    return (None, 'none')

def tc_for(d, en=None):
    lex_s = strip_niq(d['lex']).strip()
    if lex_s == 'יה':
        return ('上主', 'divine-jah')
    if d.get('divine'):
        key = 'יְהוָה' if strip_niq(d['lex']).strip() == 'יהוה' else 'אֲדֹנָי'
        return TC_DIVINE.get(key, '上主'), 'divine-glossary'
    if d.get('tc'):
        return d['tc'], 'row-rcuv2011t'
    seed = TC_seed.get(lex_s)
    if seed:
        return seed, 'lexeme-tc-seed'
    ids = d.get('ids') or []
    for x in ids:
        lx = IDIV.get(x)
        if lx and lx[1]:
            return lx[1], f'index2-label({x})'
    # per-verse index2 refs (BHS coords, via reverse verse map) — strongest identity evidence
    rk = EN2REF.get((d['b'], d['c'], d['v']))
    # candidates: 22-EN + BSB rendering/interlinear (22 EN uses Rahlfs-style spellings, e.g. Batseba/Beytsemes)
    cands = {norm_lbl(en.strip())} if en else set()
    cands |= {norm_lbl(x) for x in (d['tr'].strip(), d['il'].strip()) if x}
    cands = {ALIAS_NORM.get(nz, nz) for nz in cands}
    cands.discard('')
    if rk and cands:
        hits = collections.defaultdict(set)
        for entry in REFS_V.get(rk, []):
            rid, le, lt = entry.split('|', 2)
            if '|' in lt:
                continue
            for part in le.split('/'):
                nz = norm_lbl(part)
                if nz and nz in cands:
                    hits[lt.strip()].add(rid)
        if len(hits) == 1:
            tc1 = next(iter(hits))
            idset = hits[tc1]
            if len({i[:2] for i in idset}) == 1:
                d.setdefault('ids2', []).extend(sorted(idset))
                return tc1, f'index2-perverse({sorted(idset)[0]})'
    # identity fallback: normalized EN-label match against index2 (ref-file scope gaps, e.g. Bethlehem)
    for nz in cands:
        cands2 = LBL2.get(nz)
        if cands2 and len(cands2) == 1:
            tc1 = next(iter(cands2))
            idset = set(cands2[tc1])
            if len({i[:2] for i in idset}) == 1:
                d.setdefault('ids2', []).extend(sorted(idset))
                return tc1, f'index2-exact-label({sorted(idset)[0]})'
    if en and en.strip() in HAND_TC:
        return HAND_TC[en.strip()], 'hand-tc'
    r22 = r22_pick(lex_s, d)
    if r22 and r22.get('status') == 'provisional':
        return None, 'none-22-provisional'
    return None, 'none'

def nametype_for(d):
    lex_s = strip_niq(d['lex']).strip()
    ids = d.get('ids') or []
    tp = {('person' if x.startswith('BP') else 'place') for x in ids}
    if len(tp) == 1:
        return next(iter(tp)), 'exlb-id'
    if len(tp) > 1:
        return None, 'exlb-conflict'
    r22 = r22_pick(lex_s, d)
    if r22 and r22['kind'] in kind_type:
        extra = r22['kind'] == 'title' and strip_niq(r22['english']).lower() in ('geenna', 'gehenna')
        return ('place' if extra else kind_type[r22['kind']]), 'kind22'
    if d['b'] >= 40 and re.match(r'^N-[A-Z]+-L', d['code']):
        return 'place', 'greek-L-code'
    if d['lex'] in NT_EXTRA_PERSON:
        return 'person', 'nt-extra-person'
    if lex_s == 'שאול':
        return 'place', 'sheol'
    return None, 'none-22'

evid = []
for d in words:
    en, en_note = en_for(d)
    lex_note = 'divine-jah' if en_note == 'divine-jah' else None
    tc, tc_note = tc_for(d, en)
    nt, nt_note = nametype_for(d)
    if tc and any(x in tc for x in ('耶和華', '上帝', '祂')) and not (d.get('divine') or lex_s == 'יה'):
        tc, tc_note = None, 'forbidden-tc-cleared'
    # confidence
    if d['src'] != 'code' or en is None or tc is None or nt is None:
        conf, tier = 'C', []
    else:
        matched = 'tok' in d
        if d['divine']:
            conf, tier = 'A', 'divine-jah' if lex_note == 'divine-jah' else 'divine-glossary'
        elif matched and d.get('match', 0) >= 1.0 and en_note == 'bsb-token' and tc_note == 'row-rcuv2011t':
            conf, tier = 'A', 'zip+render+row'
        elif matched or en_note in ('default-22', 'rendering'):
            conf, tier = 'B', ';'.join(x for x in [(f'{en_note}' if not matched or en_note != 'bsb-token' else 'bsb-token'), tc_note, nt_note] if x)
        else:
            conf, tier = 'C', 'no-evidence'
    ids = d.get('ids')
    evid_str = ';'.join(filter(None, [d.get('src', ''), ('token:' + d['tok']) if 'tok' in d else en_note, tc_note, nt_note]))[:180]
    conf = conf if (en and tc and nt) else 'C'
    if not en: evid_str += ';EN-EMPTY'
    if not tc: evid_str += ';TC-EMPTY'
    if not nt: evid_str += ';NT-EMPTY'
    allids = list(dict.fromkeys(list(ids or []) + list(d.get('ids2') or [])))
    exlbp = ','.join(x for x in allids if x.startswith('BP')) or ''
    exlbl = ','.join(x for x in allids if x.startswith('BL')) or ''
    rows_out.append([d['wid'], d['cid'], d['b'], d['c'], d['v'], d['w'], d['lex'], d['code'],
                     en or '', tc or '', nt or '', exlbp, exlbl, conf, evid_str, d['src']])
rows_out.sort(key=lambda r: (r[2], r[3], r[4], r[0] or 0))
with open(f'{OUT}/word_name_map.tsv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, delimiter='\t')
    w.writerow(['WordID', 'ClauseID', 'Book', 'Chapter', 'Verse', 'Word', 'Lexeme', 'MorphologyCode',
                'EnglishName', 'ChineseName', 'NameType', 'exlbpID', 'exlblID', 'Confidence', 'Evidence', 'Notes'])
    w.writerows(rows_out)
with open(f'{OUT}/leftover_ref_tokens.tsv', 'w', encoding='utf-8') as fh:
    fh.write('token\tcount\n')
    for t, n in leftover.most_common():
        fh.write(f'{t}\t{n}\n')
print(f'word map rows: {len(rows_out)} @{time.time()-t0:.0f}s')
cc = collections.Counter(r[13] for r in rows_out)
en_empty = sum(1 for r in rows_out if not r[8]); tc_empty = sum(1 for r in rows_out if not r[9]); nt_empty = sum(1 for r in rows_out if not r[10])
print(f'confidence: {dict(cc)}; EN-empty={en_empty} TC-empty={tc_empty} NT-empty={nt_empty}')
md = f"""# Phase 3/4 assignment stats

- word-map rows: {len(rows_out)} (confidence A={cc.get('A',0)} B={cc.get('B',0)} C={cc.get('C',0)})
- EN empty: {en_empty}; TC empty: {tc_empty}; NameType empty: {nt_empty}
- leftover ref tokens (unpaired, see leftover_ref_tokens.tsv): {sum(leftover.values())}
"""
open(f'{OUT}/phase34_stats.md', 'w', encoding='utf-8').write(md)
