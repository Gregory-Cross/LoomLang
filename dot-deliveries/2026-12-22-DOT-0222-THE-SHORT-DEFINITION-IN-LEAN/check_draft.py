"""Textual packaging controls, not Lean compilation."""
from pathlib import Path
import re,json,hashlib
p=Path('Core.lean')
s=p.read_text(encoding='utf-8')
raw=json.loads(Path('PREDICTED-RECORDS.json').read_text())
# Full expected records embedded in the Lean comments must match.
lines=[json.loads(l) for l in s.splitlines() if l.startswith('{"label":"E')]
assert lines==raw and len(lines)==10
code=re.sub(r'/\-.*?\-/', '',s,flags=re.S)
code=re.sub(r'--[^\n]*','',code)
for token in ('sorry','axiom','partial','unsafe'):
    assert not re.search(r'\b'+token+r'\b',code),token
assert re.findall(r'^import\s+(.+)$',code,re.M)==['Init']
base=Path('../inputs/dot-deliveries/2026-12-22-DOT-0207-THE-EVALUATOR-ON-A-FEW-PAGES')
manifest=json.loads(Path('../public-inputs.json').read_text())
for f in manifest['files']:
    assert hashlib.sha256(Path('../inputs',f['path']).read_bytes()).hexdigest()==f['sha256']
print('Bound public blobs:',len(manifest['files']))
print('Prior physical lines:',len((base/'DEFINITION-CORRECTED.md').read_text().splitlines()),len((base/'evaluator_corrected.py').read_text().splitlines()))
print('Lean physical lines:',len(s.splitlines()))
print('Whole draft declaration counts:',*(len(re.findall(r'^'+x+r' ',s,re.M)) for x in ('def','inductive','structure','theorem')))
print('Embedded predicted records identical to JSON; ten programmes,',sum(len(x['log']) for x in raw),'logical lines.')
print('Text scan only: import Init; forbidden definition keywords absent outside comments.')
print('Lean compilation/proof checks NOT RUN.')
