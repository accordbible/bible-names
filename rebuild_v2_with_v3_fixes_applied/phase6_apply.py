#!/usr/bin/env python3
"""Phase 6 application.

Inputs: word_name_map.tsv, phase6_tc_verdicts.tsv (strip-keyed), verse_key_map.tsv,
RCUV full text. Rules:
- fix_tc / fix_en_tc: apply TC (and EN) ONLY to rows with empty TC (or empty
  per-EN fix); rows already carrying row-evidence TC keep their per-verse value.
- 'exclude': drop word rows -> phase6_excluded_rows.tsv (with citation).
- Baal homograph rule (special): keep row only if it carries a 'Baal*' ref
  token OR the RCUV verse contains 巴力 (incl. 諸巴力); otherwise exclude as a
  common noun (owner/husband/allies). Miszipped 'LORD' -> EN 'Baal'.
- Verification: every changed TC must occur in that verse's RCUV text
  (exceptions recorded; lexeme-default fills allowed when 和修本 omits the name —
  noted 'rcuv-omits').
Output: word_name_map.tsv updated in place (fields + Evidence/Confidence),
phase6_excluded_rows.tsv, phase6_apply_report.txt.
"""
import csv, collections, sqlite3, unicodedata as ud, os

HERE = os.path.dirname(os.path.abspath(__file__))
def strip_niq(s):
    return ''.join(ch for ch in ud.normalize('NFC', s or '') if not (0x0591 <= ord(ch) <= 0x05C7))

verdicts = {}
for r in csv.DictReader(open(f'{HERE}/phase6_tc_verdicts.tsv', encoding='utf-8'), delimiter='\t'):
    verdicts[strip_niq(r['lexeme']).strip()] = r
fixes = []

# curated cohort-B fixes: optional book/chapter/verse coords; exclude_with_en = exclude rows whose EN matches
for r in csv.DictReader(open(f'{HERE}/phase6_curated_fixes.tsv', encoding='utf-8'), delimiter='\t'):
    key = (strip_niq(r['lexeme']).strip(), r['book'] or None, r['chapter'] or None, r['verse'] or None)
    b = r.get('book') or ''; c = r.get('chapter') or ''; vv = r.get('verse') or ''
    fixes.append({
        'lex': strip_niq(r['lexeme']).strip(), 'b': b, 'c': c, 'v': vv,
        'action': r['action'], 'en': r.get('EN', '').strip(), 'tc': r.get('TC', '').strip(),
        'note': (r.get('note') or '').strip(), 'key': key})

rows = [r for r in csv.DictReader(open(f'{HERE}/word_name_map.tsv', encoding='utf-8'), delimiter='\t')]

en2ref = {}
for r in csv.DictReader(open(f'{HERE}/verse_key_map.tsv', encoding='utf-8'), delimiter='\t'):
    if r['enbook'] != '-1':
        k = (int(r['enbook']), int(r['ench']), int(r['envs']))
        if k not in en2ref:
            en2ref[k] = (int(r['refbook']), int(r['refch']), int(r['refvs']))

db = sqlite3.connect(os.path.expanduser('~/biblemate/data_custom/bibles/RCUV.bible'))
cur = db.cursor()
def rcuv(b, c, v):
    for tryk in (en2ref.get((b, c, v)), (b, c, v)):
        if not tryk:
            continue
        cur.execute("SELECT Scripture FROM VersesPlain WHERE Book=? AND Chapter=? AND Verse=?", tryk)
        r = cur.fetchone()
        if r and r[0]:
            return r[0]
        if b == 19:
            cur.execute("SELECT Scripture FROM VersesPlain WHERE Book=? AND Chapter=? AND Verse=?",
                        (19, tryk[1], max(1, tryk[2] - 1)))
            r = cur.fetchone()
            if r and r[0]:
                return r[0]
    return ''

kept, excluded, applied = [], [], []
rcuv_cache = {}
def text_of(r):
    k = (r['Book'], r['Chapter'], r['Verse'])
    if k not in rcuv_cache:
        rcuv_cache[k] = rcuv(int(k[0]), int(k[1]), int(k[2]))
    return rcuv_cache[k]

for r in rows:
    lex_n = strip_niq(r['Lexeme']).strip()
    eks = (r['Book'], r['Chapter'], r['Verse'])
    r['Evidence'] = r['Evidence'].replace(';TC-EMPTY', '').replace(';EN-EMPTY', '')
    # cohort-B curated fixes
    handled = False
    for fx in fixes:
        if fx['lex'] != lex_n: continue
        if fx['b'] and (fx['b'], fx['c'], fx['v']) != eks: continue
        act = fx['action']
        if act == 'exclude':
            excluded.append((r, f"curated-fix exclude: {fx['note']}")); handled = True; break
        if act == 'exclude_with_en':
            if r['EnglishName'] == fx['en']:
                excluded.append((r, f"curated-fix exclude: {fx['note']}")); handled = True; break
            continue
        if act == 'fix_tc' and fx['tc']:
            # curated cohort-B fix_tc OVERWRITES (these rows carry wrong TCs from
            # the old master); cohort-A verdict fix_tc below stays empty-only.
            if r['ChineseName'] == fx['tc'] and 'phase6B-TC' in r['Evidence']:
                pass  # idempotent re-run, already fixed
            t = text_of(r)
            r['ChineseName'] = fx['tc']; r['Confidence'] = 'B'
            r['Evidence'] += ';phase6B-TC' + ('' if (t and fx['tc'] in t) else f';rcuv({(t[:30] or "∅")})')
            if r not in applied: applied.append(r)
            break  # NB: do NOT set handled here — row must still flow to kept.append
        if act == 'escalate':
            r['Evidence'] += ';phase6-escalate'
    if handled: continue
    v = verdicts.get(lex_n)
    ek = (int(r['Book']), int(r['Chapter']), int(r['Verse']))
    # special Baal homograph class
    if v and v['lexeme'] == 'בַּעַל':
        t = text_of(r)
        is_name = ('token:Baal' in r['Evidence'] or 'Baal' in r['EnglishName']) and '巴力' in (t or '') or '諸巴力' in (t or '')
        if is_name:
            if r['EnglishName'] in ('', 'LORD'):
                r['EnglishName'] = 'Baal' if not r['EnglishName'] else r['EnglishName']
            r['ChineseName'] = r['ChineseName'] or ('諸巴力' if '諸巴力' in t else '巴力')
            r['Evidence'] += ';phase6-baal-name'
            r['Confidence'] = 'B'
            kept.append(r); continue
        excluded.append((r, f"common-noun sense; RCUV={t[:60]!r} has no 巴力; EN was {r['EnglishName']!r}"))
        continue
    if not v:
        kept.append(r); continue
    act = v['action']
    if act == 'exclude':
        excluded.append((r, f"excluded per verdict: {v['note']}"))
        continue
    t = text_of(r)
    tc = v['TC'].strip()
    if act in ('fix_en_tc', 'fix_tc'):
        if tc and not r['ChineseName']:
            r['ChineseName'] = tc
            r['Confidence'] = 'B' if r['Confidence'] in ('C', '') else r['Confidence']
            r['Evidence'] += ';phase6-TC' + ('' if (t and tc in t) else ';rcuv-omits')
            applied.append(r)
        if act == 'fix_en_tc' and v['EN'].strip():
            r['EnglishName'] = v['EN'].strip()
            r['Evidence'] += ';phase6-EN'
            applied.append(r)
        kept.append(r)
        continue
    kept.append(r)

with open(f'{HERE}/word_name_map.tsv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, delimiter='\t')
    w.writerow(['WordID', 'ClauseID', 'Book', 'Chapter', 'Verse', 'Word', 'Lexeme', 'MorphologyCode',
                'EnglishName', 'ChineseName', 'NameType', 'exlbpID', 'exlblID', 'Confidence', 'Evidence', 'Notes'])
    out = sorted(kept, key=lambda r: (int(r['Book']), int(r['Chapter']), int(r['Verse']), int(r['WordID'] or 0)))
    for r in out:
        w.writerow([r['WordID'], r['ClauseID'], r['Book'], r['Chapter'], r['Verse'], r['Word'], r['Lexeme'],
                    r['MorphologyCode'], r['EnglishName'], r['ChineseName'], r['NameType'], r['exlbpID'],
                    r['exlblID'], r['Confidence'], r['Evidence'], r['Notes']])
print(f'kept: {len(kept)}; phase6-applied: {len(applied)} (incl. re-applied); excluded: {len(excluded)}')
if excluded:
    # write only when rows exist so an idempotent re-run (0 exclusions) cannot
    # blank the cumulative record; regen-and-apply-from-pristine overwrites fully.
    with open(f'{HERE}/phase6_excluded_rows.tsv', 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh, delimiter='\t')
        w.writerow(['WordID', 'ClauseID', 'Book', 'Chapter', 'Verse', 'Word', 'Lexeme', 'EnglishName', 'ChineseName', 'Reason'])
        for r, why in excluded:
            w.writerow([r['WordID'], r['ClauseID'], r['Book'], r['Chapter'], r['Verse'], r['Word'], r['Lexeme'],
                        r['EnglishName'], r['ChineseName'], why])

with open(f'{HERE}/phase6_apply_report.txt', 'w', encoding='utf-8') as fh:
    fh.write(f'appliedTC rows: {len(applied)}\nexcluded: {len(excluded)}\n')
