"""Recompute counts from the frozen public literature table; no theorem verifier."""
import collections,csv,json,sys
from pathlib import Path
d=Path(sys.argv[1]) if len(sys.argv)>1 else Path('.')
with (d/'CASES.tsv').open() as f:
    rows=list(csv.DictReader(f, delimiter='\t'))
assert len(rows)==20 and len({r['ID'] for r in rows})==20
assert all(all(r.values()) for r in rows)
for r in rows:
    assert len(set(r['Contributors'].split())) == len(r['Contributors'].split())
    assert set(r['Contributors'].split())<=set('RSHCVL')
    assert r['Principal (inference)'] in r['Contributors'].split()
actual={
    'rows':len(rows),
    'nonexclusive':{k:[r['ID'] for r in rows if k in r['Contributors'].split()] for k in 'RSHCVL'},
    'principal':{k:[r['ID'] for r in rows if k==r['Principal (inference)']] for k in 'RSHCVL'},
    'special_language_ids':[r['ID'] for r in rows if not r['Special language'].startswith('No')]}
assert actual==json.loads((d/'COUNTS.json').read_text())
print('PASS cases',actual['rows'],'nonexclusive', {k:len(v) for k,v in actual['nonexclusive'].items()},
      'principal',{k:len(v) for k,v in actual['principal'].items()},
      'special language',actual['special_language_ids'])
