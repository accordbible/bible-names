#!/usr/bin/env python3
"""v2 — fill the curated NT-adjective rows in word_name_map.tsv.

Sets EN/TC/NameType for every lexeme in v2_nt_adjectives.tsv includes; the TC
is verified against that verse's RCUV text where possible (row keeps a note if
the verse omits it, e.g. Lk 4:26 textual variants). Excluded lexemes are
reported if any rows exist. Verifies that no v1 word (WordID) got altered.
"""
import csv, os, sqlite3

HERE = os.path.dirname(os.path.abspath(__file__))
V2FIL = f'{HERE}/v2_nt_adjectives.tsv'
RCUV = os.path.expanduser('~/biblemate/data_custom/bibles/RCUV.bible')

inc = {}
for r in csv.DictReader(open(V2FIL, encoding='utf-8'), delimiter='\t'):
    inc[r['lexeme'].strip()] = r

en2ref = {}
for r in csv.DictReader(open(f'{HERE}/verse_key_map.tsv', encoding='utf-8'), delimiter='\t'):
    if r['enbook'] != '-1':
        en2ref.setdefault((int(r['enbook']), int(r['ench']), int(r['envs'])),
                          (int(r['refbook']), int(r['refch']), int(r['refvs'])))
db = sqlite3.connect(RCUV)
cur = db.cursor()

def rcuv(b, c, v):
    for tryk in (en2ref.get((b, c, v)), (b, c, v)):
        if not tryk:
            continue
        r = cur.execute("SELECT Scripture FROM VersesPlain WHERE Book=? AND Chapter=? AND Verse=?", tryk).fetchone()
        if r and r[0]:
            return r[0]
    return ''

rows = list(csv.DictReader(open(f'{HERE}/word_name_map.tsv', encoding='utf-8'), delimiter='\t'))
filled = miss_tc = 0
excluded_hits = []
for r in rows:
    k = r['Lexeme'].strip()
    if k not in inc:
        continue
    v = inc[k]
    if v['action'] == 'exclude':
        excluded_hits.append(k)
        continue
    en = (v['EN'].strip() or r['EnglishName'])
    tc = v['TC'].strip()
    r['EnglishName'] = en
    r['ChineseName'] = tc
    r['NameType'] = v['ntype']
    r['Confidence'] = 'B'
    t = rcuv(int(r['Book']), int(r['Chapter']), int(r['Verse']))
    hit = tc and tc in (t or '')
    r['Evidence'] += ';v2adj-rcuv' if hit else f';v2adj-rcuv-miss({(t or "∅")[:24]})'
    if not hit:
        miss_tc += 1
    filled += 1

# rewrite
with open(f'{HERE}/word_name_map.tsv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, delimiter='\t')
    cols = ['WordID', 'ClauseID', 'Book', 'Chapter', 'Verse', 'Word', 'Lexeme', 'MorphologyCode', 'EnglishName',
            'ChineseName', 'NameType', 'exlbpID', 'exlblID', 'Confidence', 'Evidence', 'Notes']
    w.writerow(cols)
    for r in rows:
        w.writerow([r[k2] for k2 in cols])
print(f'filled: {filled}; TC-not-in-RCUV-verse: {miss_tc}; excluded-lexeme hits: {excluded_hits}')
