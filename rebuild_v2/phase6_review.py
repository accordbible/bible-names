#!/usr/bin/env python3
"""Phase 6 — packet builder.

Cohort A: TC-empty Tier C words -> per-lexeme packet with RCUV verse texts
plus candidate TCs (index2 refs at the BHS key, 17 names_lxx_tc for Greek).
Batches of lexemes are then hand-reviewed; verdicts land in
rebuild/phase6_tc_lexemes.tsv (lexeme -> TC) applied by phase6_apply.py.
"""
import csv, collections, json, os, re, sqlite3

HERE = os.path.dirname(os.path.abspath(__file__))
N22 = os.path.expanduser('~/dev/LXX-Rahlfs-1935/22_Translation_HebrewOT_GreekNT/translators_notes/names.tsv')
MM = os.path.expanduser('~/dev/LXX-Rahlfs-1935/24_Translation_HebrewOT_GreekNT/morphology.sqlite')
RCUV = os.path.expanduser('~/biblemate/data_custom/bibles/RCUV.bible')

k22 = {r['lexeme'].strip(): r for r in csv.DictReader(open(N22, encoding='utf-8'), delimiter='\t')}
lxx_tc = {r['lexeme'].strip(): (r['en_name'], r['tc_name']) for r in csv.DictReader(
    open(os.path.expanduser('~/dev/LXX-Rahlfs-1935/17_Chinese_translation/names_lxx_tc.tsv'), encoding='utf-8'),
    delimiter='\t')}
rows = [r for r in csv.DictReader(open(f'{HERE}/word_name_map.tsv', encoding='utf-8'), delimiter='\t')]

# ref map en->BHS key and index2 refs (same as phase34)
refs = collections.defaultdict(list)
for r in csv.DictReader(open(f'{HERE}/index2_refs_per_verse.tsv', encoding='utf-8'), delimiter='\t'):
    refs[(int(r['book']), int(r['chapter']), int(r['verse']))].append((r['id'], r['en_label'], r['tc_label']))
en2ref = {}
for r in csv.DictReader(open(f'{HERE}/verse_key_map.tsv', encoding='utf-8'), delimiter='\t'):
    if r['enbook'] != '-1':
        en2ref.setdefault((int(r['enbook']), int(r['ench']), int(r['envs'])),
                          (int(r['refbook']), int(r['refch']), int(r['refvs'])))
db = sqlite3.connect(RCUV)
cur = db.cursor()
def rcuv_text(ek):
    b, c, v = en2ref.get(ek, (-1, -1, -1)) or ek
    try:
        cur.execute("SELECT Scripture FROM VersesPlain WHERE Book=? AND Chapter=? AND Verse=?", (b, c, v))
        r = cur.fetchone()
        return (r[0] or '') if r else ''
    except Exception:
        return ''
# Psalms in ref file: title-as-v1 -> plain MT text; try main key then shifted
def rcuv_for(ek):
    b, c, v = ek
    t = rcuv_text(ek)
    if not t and b == 19:
        t = rcuv_text((19, c, max(1, v - 1)))
    return t

mm = sqlite3.connect(MM)
def render(b, c, v, wid):
    cur2 = mm.cursor()
    cur2.execute("SELECT Translation, Interlinear FROM morphology WHERE Book=? AND Chapter=? AND Verse=? AND WordID=?",
                 (b, c, v, wid))
    r = cur2.fetchone()
    return (r[0], r[1]) if r else ('', '')

pkt = []
for r in rows:
    if r['ChineseName'] or r['Confidence'] != 'C':
        continue
    ek = (int(r['Book']), int(r['Chapter']), int(r['Verse']))
    t = rcuv_for(ek)
    rk = en2ref.get(ek, (-1, -1, -1))
    cands = [lt for (_i, _e, lt) in refs.get(rk, []) if '|' not in lt]
    r22 = k22.get(r['Lexeme'])
    en, il = render(ek[0], ek[1], ek[2], r['WordID'])
    pkt.append((r['Lexeme'], ek, r['EnglishName'], en or il, t[:80], cands))
by_lex = collections.OrderedDict()
for p in pkt:
    by_lex.setdefault(p[0], []).append(p)
print(f'Cohort A packets: {len(pkt)} words / {len(by_lex)} lexemes\n', flush=True)
with open(f'{HERE}/phase6_cohortA_packet.tsv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, delimiter='\t')
    w.writerow(['lexeme', 'Book', 'Chapter', 'Verse', 'defaultEN', 'render', 'rcuv_text_80', 'idx2_tcs'])
    for lex, ps in by_lex.items():
        for p in ps[:3]:
            w.writerow([lex, p[1][0], p[1][1], p[1][2], p[2], p[3], p[4], ';'.join(p[5])])
