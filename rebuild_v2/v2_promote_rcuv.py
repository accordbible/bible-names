#!/usr/bin/env python3
"""v2 — normalize v2adj miss rows to Tier C (same as v1 practice: RCUV-elided
renderings stay C with a note) and promote RCUV-confirmed C rows to B
(';phase6-rcuv'). Idempotent: only C rows are promoted.
"""
import csv, os, sqlite3

HERE = os.path.dirname(os.path.abspath(__file__))
en2ref = {}
for r in csv.DictReader(open(f'{HERE}/verse_key_map.tsv', encoding='utf-8'), delimiter='\t'):
    if r['enbook'] != '-1':
        en2ref.setdefault((int(r['enbook']), int(r['ench']), int(r['envs'])),
                          (int(r['refbook']), int(r['refch']), int(r['refvs'])))
db = sqlite3.connect(os.path.expanduser('~/biblemate/data_custom/bibles/RCUV.bible'))
cur = db.cursor()

def rcuv(b, c, v):
    for tryk in (en2ref.get((b, c, v)), (b, c, v)):
        if not tryk:
            continue
        r = cur.execute("SELECT Scripture FROM VersesPlain WHERE Book=? AND Chapter=? AND Verse=?", tryk).fetchone()
        if r and r[0]:
            return r[0]
        if b == 19:
            r = cur.execute("SELECT Scripture FROM VersesPlain WHERE Book=? AND Chapter=? AND Verse=?",
                            (19, tryk[1], max(1, tryk[2] - 1))).fetchone()
            if r and r[0]:
                return r[0]
    return ''

path = f'{HERE}/word_name_map.tsv'
rows = list(csv.DictReader(open(path, encoding='utf-8'), delimiter='\t'))
to_c = promo = 0
for r in rows:
    if 'v2adj' in r['Evidence'] and 'v2adj-rcuv-miss' in r['Evidence']:
        if r['Confidence'] == 'B':
            r['Confidence'] = 'C'; to_c += 1
for r in rows:
    if r['Confidence'] == 'C' or (r['Confidence'] == 'B' and 'v2adj-rcuv-miss' in r['Evidence']):
        t = rcuv(int(r['Book']), int(r['Chapter']), int(r['Verse']))
        probe = r['ChineseName'] or r['EnglishName']
        if probe and probe in (t or ''):
            r['Confidence'] = 'B'
            r['Evidence'] += ';phase6-rcuv'
            promo += 1

with open(path, 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, delimiter='\t')
    cols = list(rows[0].keys())
    w.writerow(cols)
    for r in rows:
        w.writerow([r[k] for k in cols])
from collections import Counter
print(f'v2adj miss rows → C: {to_c}; C rows promoted to B: {promo}')
print('conf now:', dict(Counter(r['Confidence'] for r in rows)))
