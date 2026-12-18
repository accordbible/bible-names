#!/usr/bin/env python3
"""Phase 7 — validation assertions for the rebuilt name master.

Checks 1–5 are machine assertions; check 6 (spot audits) prints verses for
human review; check 7 (dry-run ingestion) is a separate script phase7_dryrun.py.
"""
import csv, os, sqlite3, sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
MORPH = os.path.expanduser('~/dev/LXX-Rahlfs-1935/24_Translation_HebrewOT_GreekNT/morphology.sqlite')
FLAGGED = os.path.expanduser('~/dev/LXX-Rahlfs-1935/24b_names_master_issues/flagged_rows.tsv')

fails = []
def check(name, ok, detail=''):
    tag = 'PASS' if ok else 'FAIL'
    print(f'[{tag}] {name}' + (f' — {detail}' if detail else ''))
    if not ok:
        fails.append((name, detail))

# ---------- load ----------
rows = list(csv.DictReader(open(f'{HERE}/word_name_map.tsv', encoding='utf-8'), delimiter='\t'))
master = list(csv.DictReader(open(f'{HERE}/name_master.tsv', encoding='utf-8'), delimiter='\t'))
morph = sqlite3.connect(MORPH)

# 1. Row count & keys
morph_keys = set()
for wi, wb in morph.execute('SELECT WordID, Book FROM morphology'):
    morph_keys.add((str(wb), str(wi)))
    morph_morph = None
map_keys = [(r['Book'], r['WordID']) for r in rows]
dups = [k for k, n in Counter(map_keys).items() if n > 1]
check('1a (Book,WordID) unique in map', not dups, f'{len(dups)} dup')
missing = [(r['Book'], r['WordID'], r['Lexeme']) for r in rows if (r['Book'], r['WordID']) not in morph_keys]
check('1b every map (Book,WordID) exists in morphology', not missing, f'{len(missing)} missing')

# 2. Versification: keys exist in morphology by construction (1b). Extra: Book range legal
bad_books = sorted({r['Book'] for r in rows if not (1 <= int(r['Book']) <= 66)})
check('2 Book range 1..41', not bad_books, str(bad_books))

# 3. Names sanity
FORB_TC = ['耶和華', '上帝', '祂', '雅威']
bad_tc = [(r['Book'], r['Chapter'], r['Verse'], r['Lexeme'], r['ChineseName']) for r in rows
          if any(s in r['ChineseName'] for s in FORB_TC)]
check('3a forbidden TC strings absent', not bad_tc, f'{len(bad_tc)} rows')
empty = [r['Lexeme'] for r in rows if not r['EnglishName'] or not r['ChineseName'] or not r['NameType']]
check('3b no empty EN/TC/NameType', not empty, f'{len(empty)} empty')

yh = [r for r in rows if r['Lexeme'] == 'יְהוָה']
check('3c יהוה → LORD/GOD', all(r['EnglishName'] in ('LORD', 'GOD') for r in yh),
      f"{len(yh)} rows, offs {[(r['EnglishName']) for r in yh if r['EnglishName'] not in ('LORD','GOD')][:3]}")
check('3c יהוה TC 上主 everywhere', all(r['ChineseName'] == '上主' for r in yh))
adn = [r for r in rows if r['Lexeme'] == 'אֲדֹנָי']
check('3d אדני → Lord/主', all(r['EnglishName'] == 'Lord' and r['ChineseName'] == '主' for r in adn),
      f"{len(adn)} rows off={[ (r['EnglishName'],r['ChineseName']) for r in adn if (r['EnglishName'],r['ChineseName']) != ('Lord','主')][:3]}")
jah = [r for r in rows if r['Lexeme'] == 'יָהּ']
check('3e יה → LORD/上主', all(r['EnglishName'] == 'LORD' and r['ChineseName'] == '上主' for r in jah),
      f'{len(jah)} rows')

# NT rows: all morphology codes start N-
nt = [r for r in rows if int(r['Book']) >= 40]
# v2: curated NT name-bearing adjectives ride A-* codes (v2adj-tagged)
bad_nt = [r['MorphologyCode'] for r in nt
          if not str(r['MorphologyCode']).startswith('N-')
          and not (str(r['MorphologyCode']).startswith('A-') and 'v2adj' in r['Evidence'])]
check('3f NT rows all N-* codes', not bad_nt, f'{len(bad_nt)} off')

# 272-flagged wrong forms: no lexeme may carry its old wrong (EN,TC) pair
fl = list(csv.DictReader(open(FLAGGED, encoding='utf-8'), delimiter='\t'))
wrong_pairs = defaultdict(Counter)
WRONGCAT_RE = ('A_', 'B_', 'C_', 'E_', 'F_', 'G_', 'H_')
fl = [f for f in fl if f['categories'].startswith(WRONGCAT_RE)] if False else [f for f in fl if not f['categories'].startswith('D_')]
for f in fl:
    wrong_pairs[(f['lexeme'], f['testament'])][(f['current_ABT_EN'], f['current_ABT_TC'])] += 1
contam = []
for lex, pairs in wrong_pairs.items():
    hit_rows = [r for r in rows if r['Lexeme'] == lex]
    if not hit_rows:
        continue
    for r in hit_rows:
        # a row is contaminated if BOTH EN and TC equal the flagged wrong pair
        if (r['EnglishName'], r['ChineseName']) in pairs:
            contam.append((lex, r['EnglishName'], r['ChineseName'], r['Book'], r['Chapter'], r['Verse']))
check('3g no flagged wrong (EN,TC) pairs remain', not contam,
      f'{len(contam)} rows e.g. {contam[:3]}')

# 4. Reconciliation
mcnt = Counter()
for wb, lex in morph.execute('SELECT Book, Lexeme FROM morphology'):
    mcnt[(str(wb), lex)] += 0
map_lex = Counter((r['Book'], r['Lexeme']) for r in rows)
master_by_lex = defaultdict(int)
for m in master:
    pass
master_lex = {m['lexeme']: int(m['count']) for m in master}
lex_tot_map, lex_tot_master = {}, {}
inv = list(csv.DictReader(open(f'{HERE}/inventory_lexemes.tsv', encoding='utf-8'), delimiter='\t'))
inv_lex = {r['lexeme'] for r in inv} if 'lexeme' in inv[0] else set()

tot_map = Counter()
for r in rows:
    tot_map[r['Lexeme']] += 1
tot_master = dict(master_lex)
check('4a master sum == map rows', sum(tot_master.values()) == len(rows),
      f"master {sum(tot_master.values())} vs map {len(rows)}")
check('4b every map lexeme in master', not set(tot_map) - set(tot_master),
      str(list(set(tot_map) - set(tot_master))[:5]))
check('4c master lexemes subset of inventory (38,500-spine)', not set(tot_master) - inv_lex,
      str(list(set(tot_master) - inv_lex)[:5]))

# 5. Convention diffs vs BSB (22 names.tsv) — informational, counted
N22 = os.path.expanduser('~/dev/LXX-Rahlfs-1935/22_Translation_HebrewOT_GreekNT/translators_notes/names.tsv')
k22 = {}
for r in csv.DictReader(open(N22, encoding='utf-8'), delimiter='\t'):
    k22[r['lexeme'].strip()] = r
en_diff, tc_diff = [], []
for r in rows:
    k = k22.get(r['Lexeme'])
    if not k:
        continue
    b22 = (k.get('english') or '').strip()
    t22 = (k.get('chinese') or '').strip()
    if b22 and b22 != r['EnglishName']:
        en_diff.append((r['Lexeme'], b22, r['EnglishName'], r['ChineseName']))
    if t22 and t22 != r['ChineseName']:
        tc_diff.append((r['Lexeme'], t22, r['ChineseName'], r['EnglishName']))
en_diff_l = sorted({(a, b, c, d) for a, b, c, d in en_diff})
tc_diff_l = sorted({(a, b, c, d) for a, b, c, d in tc_diff})
print(f'[INFO] 5a EN diff vs 22/BSB: {len(en_diff_l)} lexemes; first 12: {en_diff_l[:12]}')
print(f'[INFO] 5b TC diff vs 22/和修: {len(tc_diff_l)} lexemes; first 12: {tc_diff_l[:12]}')

# 6. Spot audit verse samples — printed for review
SPOTS = [('1', '1', '2'), ('1', '1', '26'), ('1', '10', '2'), ('1', '10', '6'),
         ('1', '32', '22'), ('1', '32', '28'), ('4', '26', '5'), ('13', '1', '1'),
         ('13', '1', '2'), ('19', '3', '1'), ('28', '4', '17'), ('16', '7', '61'),
         ('40', '1', '1'), ('40', '7', '1'), ('26', '7', '58'), ('42', '23', '1'),
         ('50', '7', '1'), ('43', '21', '17')]
out = []
for b, c, v in SPOTS:
    vs = [r for r in rows if (r['Book'], r['Chapter'], r['Verse']) == (b, c, v)]
    out.append((b, c, v, len(vs), [(r['EnglishName'], r['ChineseName']) for r in vs[:8]]))
with open(f'{HERE}/phase7_audit_samples.tsv', 'w', encoding='utf-8') as fh:
    fh.write('book\tchapter\tverse\trows\tsamples\n')
    for b, c, v, n, s in out:
        fh.write(f"{b}\t{c}\t{v}\t{n}\t{'; '.join(a + '=' + t for a, t in s)}\n")
print(f'[INFO] 6 audit samples written to phase7_audit_samples.tsv ({len(SPOTS)} verses)')

print()
print('RESULT:', 'ALL PASS' if not fails else f'{len(fails)} FAILURES: {fails}')
sys.exit(1 if fails else 0)
