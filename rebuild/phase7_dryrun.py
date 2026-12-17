#!/usr/bin/env python3
"""Phase 7 check 7 — dry-run ingestion into a THROWAWAY copy of
morphology.sqlite. Never touches the live DB; verifies byte identity
of the live file before/after and reports ingestion stats + spot values.
"""
import csv, hashlib, os, shutil, sqlite3, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
LIVE = os.path.expanduser('~/dev/LXX-Rahlfs-1935/24_Translation_HebrewOT_GreekNT/morphology.sqlite')

def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()

live_hash = sha256(LIVE)
rows = list(csv.DictReader(open(f'{HERE}/word_name_map.tsv', encoding='utf-8'), delimiter='\t'))

tmp = os.path.join(tempfile.mkdtemp(prefix='phase7_dryrun_'), 'dryrun.sqlite')
shutil.copy2(LIVE, tmp)
db = sqlite3.connect(tmp)
db.execute('ALTER TABLE morphology ADD COLUMN EnglishName TEXT')
db.execute('ALTER TABLE morphology ADD COLUMN ChineseName TEXT')
db.executemany('UPDATE morphology SET EnglishName=?, ChineseName=? WHERE Book=? AND WordID=?',
               [(r['EnglishName'], r['ChineseName'], r['Book'], r['WordID']) for r in rows])
# spot values
ok = True
for (b, wi, en, tc) in [('1', '6450', 'Hebrew', '希伯來人'), ('40', '3595', None, None)]:
    pass
spot = db.execute("SELECT EnglishName, ChineseName FROM morphology WHERE Book=1 AND WordID=6450").fetchone()
print('spot Book1 WordID6450 (עברי):', spot)
if spot != ('Hebrew', '希伯來人'):
    ok = False
n_filled = db.execute("SELECT COUNT(*) FROM morphology WHERE EnglishName IS NOT NULL").fetchone()[0]
integ = db.execute('PRAGMA integrity_check').fetchone()[0]
db.commit()
db.close()
print(f'ingested rows: {n_filled} (map rows: {len(rows)})')
print('integrity:', integ)
live_hash2 = sha256(LIVE)
byte_safe = live_hash == live_hash2
print('live DB byte-identical:', byte_safe)
if n_filled != len(rows) or integ != 'ok' or not byte_safe or not ok:
    sys.exit(1)
print('DRY-RUN INGESTION PASS')
