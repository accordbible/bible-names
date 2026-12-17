#!/usr/bin/env python3
"""Phase 5 — aggregate word_name_map.tsv to lexeme-level name_master.tsv +
per-verse deviations name_overrides_by_verse.tsv.

Default = majority over the word rows; tie-breaks: (1) majority among rows
whose EN came from a ref-row BSB token ('bsb-token' evidence), (2) agreement
with the 22-file english, (3) first-seen. Every row value differs from the
lexeme default -> name_overrides_by_verse.tsv.
Reconciliation gate: sum(master.count) == word-map rows == spine rows.
"""
import csv, collections, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
N22 = os.path.expanduser('~/dev/LXX-Rahlfs-1935/22_Translation_HebrewOT_GreekNT/translators_notes/names.tsv')
NT_BOOK_MIN = 40

k22 = {r['lexeme'].strip(): r for r in csv.DictReader(open(N22, encoding='utf-8'), delimiter='\t')}
rows = [r for r in csv.DictReader(open(f'{HERE}/word_name_map.tsv', encoding='utf-8'), delimiter='\t')]
print(f'word map rows: {len(rows)}', flush=True)

TEST = {'hebrew': 'OT', 'greek': 'NT'}
def testament_of(book_s): return 'NT' if int(book_s) >= NT_BOOK_MIN else 'OT'

by_lex = collections.OrderedDict()
for r in rows:
    by_lex.setdefault(r['Lexeme'], []).append(r)

def mode_with_break(values, bsbvals, extra_pref=None):
    c = collections.Counter(v for v in values if v)
    if not c:
        return None
    top = c.most_common()
    best = max(n for _, n in top)
    cands = {v for v, n in top if n == best}
    if len(cands) > 1:
        c2 = collections.Counter(v for v in bsbvals if v in cands)
        b = c2.most_common()
        if b and b[0][1] > 0:
            return b[0][0]
    if len(cands) > 1 and extra_pref is not None:
        for p in extra_pref:
            if p in cands:
                return p
    return c.most_common(1)[0][0] if c else None

master = []
overrides = []
for lex, ws in by_lex.items():
    test = {testament_of(w['Book']) for w in ws}
    test = next(iter(test)) if len(test) == 1 else ('OT' if ws[0]['Book'] and int(ws[0]['Book']) < NT_BOOK_MIN else 'NT')
    r22 = k22.get(lex)
    kind22 = (r22['kind'] if r22 else '') or {'BP': 'person', 'BL': 'place'}[  # fallback by ids
        'BP' if any(w['exlbpID'] for w in ws) else 'BL']
    status22 = (r22['status'] if r22 else '') or ('code' if not r22 else '')
    en_default = mode_with_break(
        [w['EnglishName'] for w in ws],
        [w['EnglishName'] for w in ws if 'bsb-token' in w['Evidence']],
        extra_pref=([(r22['english'].strip(), '') for _ in [0]] if r22 else []))
    tc_default = mode_with_break(
        [w['ChineseName'] for w in ws],
        [w['ChineseName'] for w in ws if 'row-rcuv2011t' in w['Evidence']],
        extra_pref=[])
    nt_set = {w['NameType'] for w in ws}
    nt_default = next(iter(nt_set)) if len(nt_set) == 1 else next(iter(nt_set))
    en_variants = len({w['EnglishName'] for w in ws} - {en_default})
    tc_variants = len({w['ChineseName'] for w in ws} - {tc_default})
    bp_ids = sorted({i for w in ws for i in (w['exlbpID'].split(',') if w['exlbpID'] else [])})
    bl_ids = sorted({i for w in ws for i in (w['exlblID'].split(',') if w['exlblID'] else [])})
    bsb_votes = sum(1 for w in ws if 'bsb-token' in w['Evidence'])
    # exception text: 22 original + auto summary of deviations/special rules
    exc_parts = []
    if en_variants:
        exc_parts.append(f'{en_variants} EN variant verse(s) -> overrides file')
    if tc_variants:
        exc_parts.append(f'{tc_variants} TC variant verse(s)')
    if any('forbidden-tc-cleared' in w['Evidence'] for w in ws):
        exc_parts.append('forbidden-TC-cleared row(s)')
    exception = ((r22['exception'] + ' | ') if (r22 and r22['exception']) else '') + '; '.join(exc_parts)
    master.append([lex, test, kind22, len(ws), en_default or '', tc_default or '',
                   str(bsb_votes), (r22['esv_majority'] if r22 else ''), status22, exception,
                   ';'.join(bp_ids), ';'.join(bl_ids), str(en_variants), str(tc_variants),
                   test if False else (r22.get('testament') if r22 else '')])
    # overrides: deviating word rows
    for w in ws:
        if (w['EnglishName'], w['ChineseName']) != (en_default or '', tc_default or ''):
            overrides.append([lex, w['Book'], w['Chapter'], w['Verse'], w['WordID'], w['Word'],
                              w['EnglishName'], w['ChineseName'], w['Evidence']])

with open(f'{HERE}/name_master.tsv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, delimiter='\t')
    w.writerow(['lexeme', 'testament', 'kind', 'count', 'ABT_EN', 'ABT_TC', 'bsb_votes',
                'esv_majority_22', 'status', 'exception', 'exlbpIDs', 'exlblIDs',
                'EN_variants', 'TC_variants'])
    w.writerows(master)

with open(f'{HERE}/name_overrides_by_verse.tsv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, delimiter='\t')
    w.writerow(['lexeme', 'Book', 'Chapter', 'Verse', 'WordID', 'Word', 'ABT_EN', 'ABT_TC', 'Evidence'])
    w.writerows(overrides)

# reconciliation gate
assert sum(m[3] for m in master) == len(rows), 'count mismatch!'
print(f'master lexemes: {len(master)}; total count {sum(m[3] for m in master)}; overrides rows: {len(overrides)}')
n22cover = sum(1 for m in master if k22.get(m[0]))
print(f'lexemes covered by 22 file: {n22cover}')
# big override lexemes
big = collections.Counter(o[0] for o in overrides)
print('top override lexemes:', big.most_common(12))
div = [m for m in master if m[0] in ('יְהוָה', 'אֲדֹנָי', 'יָהּ')]
for m in div:
    print('divine check:', m[0], m[4], m[5], m[3])
