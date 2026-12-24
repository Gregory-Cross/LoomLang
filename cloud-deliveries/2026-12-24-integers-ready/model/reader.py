"""Compares the reader's answers with ours. usage: python3 reader.py READER.tsv"""
import csv, re, sys
A = {r['id']: r for r in csv.DictReader(open('../questions/answers.tsv'), delimiter='\t')}
same = 0; n = 0
for r in csv.DictReader(open(sys.argv[1]), delimiter='\t'):
    a = A[r['id']]; n += 1
    how = 'paid' if a['what happens'].startswith('paid') else 'construction' if 'Construction' in a['what happens'] else 'work'
    if 'PairCheck' in a['what happens']: how = 'construction' if 'by (0,' in a['what happens'] else 'work'
    mine = [a['result'], a['work'], a['construction'], how]; his = [r['result'], r['W'], r['C'], r['disposition']]
    if mine == his: same += 1
    else: print('DIFFERS', r['id'], a['here'][:40], 'ours', [m[:60] for m in mine], 'reader', [h[:60] for h in his])
    if how != 'paid': print('  refusal', r['id'], '| ours:', a['what happens'], '| reader:', r['note'])
print(n, 'answers,', same, 'the same in result, work, construction and what happens')
