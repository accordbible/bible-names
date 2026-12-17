#!/usr/bin/env python3
"""Phase 2 v2 - candidate inventory (word spine + curated additions + per-lexeme summary).

Spine:
  OT  : MorphologyCode startswith 'nmpr'
  NT  : N-*-P (person), N-*-L (place), N-*-T (titled/group noun); A-*PG/LG adjectives excluded (Q2);
        Ὦ (N-NSN-LI) marked non-name.
Curated additions: 22-file lexemes whose words carry other codes (Pharaoh/Sheol/Satan/Baal/..., subs),
        matched by niqqud-stripped lexeme equality.
Outputs: name_word_spine.tsv, inventory_lexemes.tsv, phase2_report.md
"""
import csv, sqlite3, re, os, unicodedata, collections, time

BASE = os.path.expanduser('~/dev/LXX-Rahlfs-1935/24_Translation_HebrewOT_GreekNT')
OUT = os.path.expanduser('~/dev/LXX-Rahlfs-1935/24b_names_master_issues/rebuild_v2')
N22 = os.path.expanduser('~/dev/LXX-Rahlfs-1935/22_Translation_HebrewOT_GreekNT/translators_notes/names.tsv')
t0 = time.time()
PUNCT = re.compile(r"[\[\](){};:,.!?“”\"'’‘—–\-]")
def strip_niq(s):
    return ''.join(ch for ch in unicodedata.normalize('NFC', s or '') if not (0x0591 <= ord(ch) <= 0x05C7))
def norm(s):
    return [w.lower() for w in PUNCT.sub(' ', unicodedata.normalize('NFC', s or '')).split() if w]
def tk_match(token, labels):
    tl = token.lower()
    if tl in labels: return 1.0
    for lb in labels:
        if len(tl) >= 4 and len(lb) >= 4 and (tl.startswith(lb) or lb.startswith(tl)): return 0.75
    return 0.0

k22 = {}
for r in csv.DictReader(open(N22, encoding='utf-8'), delimiter='\t'):
    k22[r['lexeme'].strip()] = r

vmap = {}
for r in csv.DictReader(open(f'{OUT}/verse_key_map.tsv', encoding='utf-8'), delimiter='\t'):
    if r['enbook'] != '-1':
        vmap[(int(r['refbook']), int(r['refch']), int(r['refvs']))] = (int(r['enbook']), int(r['ench']), int(r['envs']))

ref_rows = [r for r in csv.DictReader(open(f'{OUT}/reference_cleaned.tsv', encoding='utf-8'), delimiter='\t') if r['ABT'].strip()]

m = sqlite3.connect(BASE + '/morphology.sqlite')
NT_PAT = re.compile(r'^N-[A-Z]+-[PLT]')
NT_ADJ = re.compile(r'^A-[A-Z]+-P[GL]')
lab, label_n = {}, {}
spine = []
for b, c, v, wid, cid, w, lex, code, tr, il in m.execute(
    "SELECT Book,Chapter,Verse,WordID,ClauseID,Word,Lexeme,MorphologyCode,Translation,Interlinear FROM morphology ORDER BY Book,Chapter,Verse,WordID"):
    k = (b, c, v)
    lab.setdefault(k, set()); label_n.setdefault(k, 0)
    code = code or ''
    is_name = (code.startswith('nmpr')) if b < 40 else bool(NT_PAT.match(code))
    nonname = (b >= 40 and code == 'N-NSN-LI')
    if b >= 40:
        lab[k].update(norm(tr) + norm(il)); label_n[k] += 1
    if is_name and not nonname:
        lab[k].update(norm(tr) + norm(il)); label_n[k] += 1
        spine.append([b, c, v, wid, cid, w, lex, code, tr or '', il or '', ''])
print(f'spine by code: {len(spine)}', flush=True)

# curated additions from 22 file (testament values are 'hebrew'/'greek' in the 22 file)
TEST = {'hebrew': 'OT', 'greek': 'NT'}
# full morphology word list (Book,Chapter,Verse,WordID,Lexeme,MorphologyCode) indexed by stripped lexeme
alllex = collections.defaultdict(list)
for b, c, v, wid, lex, code in m.execute(
    "SELECT Book,Chapter,Verse,WordID,Lexeme,MorphologyCode FROM morphology ORDER BY Book,Chapter,Verse,WordID"):
    kk = strip_niq(lex or '').strip()
    alllex[kk].append((b, c, v, wid, code))
added = collections.Counter()
codeless22 = []
have = {(s[0], s[1], s[2], s[3]) for s in spine}
alllex = collections.defaultdict(list)
for b, c, v, wid, lex, code, tr, il in m.execute(
    "SELECT Book,Chapter,Verse,WordID,Lexeme,MorphologyCode,Translation,Interlinear FROM morphology ORDER BY Book,Chapter,Verse,WordID"):
    kk = strip_niq(lex or '').strip()
    alllex[kk].append((b, c, v, wid, code, set(norm(tr)) | set(norm(il))))
TEST = {'hebrew': 'OT', 'greek': 'NT'}
for lx22, r22 in k22.items():
    tst = TEST.get(r22['testament'], 'OT')
    if tst != 'OT':
        continue  # OT curated additions only; NT lexemes resolved by codes or stay per Q2
    kk = strip_niq(lx22).strip()
    lst = alllex.get(kk, [])
    if not lst:
        continue
    en22 = (r22['english'] or '').lower()
    en2parts = [p for p in re.split(r'[\s/]+', en22) if p]
    n = 0
    for (b, c, v, wid, code, lbls) in lst:
        if code.startswith('nmpr') or (b, c, v, wid) in have:
            continue
        # English-rendering guard: the word's own rendering must look like the 22 name
        ok = any(et in lbls or (len(et) >= 5 and any(lb.startswith(et) for lb in lbls)) for et in en2parts)
        if not ok:
            continue
        spine.append([b, c, v, wid, '', '', lx22, code, '', '', 'CURATED'])
        have.add((b, c, v, wid))
        n += 1
    if n:
        added[lx22] = n
    elif en2parts:
        # 22 lexeme with words in morphology but none passing the guard -> record for review
        if all((b, c, v, wid) in have for (b, c, v, wid, code, lbls) in lst):
            pass
        else:
            codeless22.append((lx22, len(lst)))

# attachment pairing per-word
word_at = collections.defaultdict(list)
for i, s in enumerate(spine):
    word_at[(s[0], s[1], s[2])].append(i)
render = [set() for _ in spine]
for i, s in enumerate(spine):
    render[i] = set(norm(s[8]) if s[8] else []) | set(norm(s[9]) if s[9] else [])
unatt = 0
attach_ids = collections.defaultdict(set)
n_att_rows = 0
for r in ref_rows:
    rk = (int(r['book']), int(r['chapter']), int(r['verse']))
    ek = vmap.get(rk)
    token = r['ABT'].strip()
    if not ek:
        unatt += 1; continue
    parts = [p.strip() for p in re.split(r'[,\s]+', token) if p.strip()]
    ids = [t for t in r['exlb_id'].replace(' ', '').split(',') if t]
    got = False
    for i in word_at.get(ek, []):
        if any(tk_match(p, render[i]) for p in parts):
            for x in ids:
                attach_ids[i].add(x)
            got = True
    if not got:
        unatt += 1
    else:
        n_att_rows += 1
print(f'ref rows attached: {n_att_rows}/{len(ref_rows)} (unattached {unatt})', flush=True)

# v2: NT name-bearing adjectives (plan Q2 deferred follow-up)
# curated verdicts in v2_nt_adjectives.tsv; included lexemes' A-* rows appended with flag V2ADJ
have_v2 = {(s[0], s[1], s[2], s[3]) for s in spine}
v2_add = 0
for r in csv.DictReader(open(f'{OUT}/v2_nt_adjectives.tsv', encoding='utf-8'), delimiter='\t'):
    if r['action'] != 'include':
        continue
    lex = r['lexeme'].strip()
    for (b, c, v, wid, code, lbls) in alllex.get(lex, []):
        if (b, c, v, wid) in have_v2:
            continue
        if not code.startswith('A-'):
            continue
        spine.append([b, c, v, wid, '', '', lex, code, '', '', 'V2ADJ'])
        have_v2.add((b, c, v, wid))
        v2_add += 1
print(f'v2 NT-adjective rows added: {v2_add}', flush=True)

# write spine
with open(f'{OUT}/name_word_spine.tsv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, delimiter='\t')
    w.writerow(['WordID', 'ClauseID', 'Book', 'Chapter', 'Verse', 'Word', 'Lexeme', 'MorphologyCode',
                'EnglishName', 'ChineseName', 'NameType', 'exlbpID', 'exlblID', 'Confidence', 'Evidence', 'Notes'])
    for i, s in enumerate(spine):
        ids = sorted(attach_ids.get(i, []))
        exlbp = ','.join(x for x in ids if x.startswith('BP')) or ''
        exlbl_ = ','.join(x for x in ids if x.startswith('BL')) or ''
        notes = 'non-name-candidate' if s[0] == -1 else ('curated(additions from 22 file)' if s[10] == 'CURATED' else '')
        w.writerow([s[3], s[4], s[0], s[1], s[2], s[5], s[6], s[7], '', '', '', exlbp, exlbl_, '', '', notes])

# per-lexeme summary
key = lambda s: (s[6], 'OT' if s[0] < 40 else 'NT')
lexw = collections.defaultdict(list)
for i, s in enumerate(spine):
    lexw[key(s)].append(i)
rows = []
for (lex, tst), idxs in sorted(lexw.items()):
    verses = len({(spine[i][0], spine[i][1], spine[i][2]) for i in idxs})
    ids = sorted({x for i in idxs for x in attach_ids.get(i, [])})
    r22 = k22.get(lex)
    curated = any(spine[i][10] == 'CURATED' for i in idxs)
    src = 'code' if any(spine[i][10] != 'CURATED' for i in idxs) else 'curated'
    src = src + '+22' if r22 else src
    rows.append({'lexeme': lex, 'testament': tst, 'word_count': len(idxs), 'verse_count': verses,
                 'attached_exlb_ids': ';'.join(ids)[:200],
                 'kind22': (r22 or {}).get('kind', ''), 'english22': (r22 or {}).get('english', ''),
                 'src': src,
                 'notes': 'curated-additions' if curated else ''})
with open(f'{OUT}/inventory_lexemes.tsv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, delimiter='\t', fieldnames=list(rows[0].keys()))
    w.writeheader(); w.writerows(rows)
n22missing = [r['lexeme'] for r in rows if not r['kind22']]
ot_words = sum(int(r['word_count']) for r in rows if r['testament'] == 'OT')
nt_words = sum(int(r['word_count']) for r in rows if r['testament'] == 'NT')
md = f"""# Phase 2 inventory (v2)

- spine words: {len(spine)} (OT {ot_words}; NT {nt_words})
- lexemes: {len(rows)} (OT {sum(1 for r in rows if r['testament']=='OT')}; NT {sum(1 for r in rows if r['testament']=='NT')})
- ref attachments: {n_att_rows}/{len(ref_rows)} rows paired to a spine word; unattached {unatt} ({100*unatt/len(ref_rows):.1f}%)
- curated OT additions (22-file lexemes in non-nmpr codes): {sum(added.values())} words / {len(added)} lexemes: {', '.join(f'{k}({v})' for k,v in added.most_common(10))}...
- lexemes in spine but not in 22-file: {len(n22missing)}: {'; '.join(n22missing) or '-'}
- Ὦ (N-NSN-LI) = vocative interjection → treated as non-name candidate (marked in spine Notes).
- NT group adjectives (A-*PG/LG, e.g. Ἰουδαῖος 194x) remain OUT of the spine per Q2 (deferred follow-up mechanism
  recorded in plan); their ref rows appear in the unattached set and will be handled by per-lexeme defaults.

## Unattached ref token families (Phase 6 review targets)
{chr(10).join('- ' + t for t in ['NT adjective tokens (Jews/Pharisees/Sadducees etc.) per Q2', 'doubled-token/garbage ref rows (Phase 0 noted ~290)', 'minor rendering mismatches'])}
"""
open(f'{OUT}/phase2_report.md', 'w', encoding='utf-8').write(md)
print(f'DONE spine={len(spine)} lexemes={len(rows)} @{time.time()-t0:.0f}s')
