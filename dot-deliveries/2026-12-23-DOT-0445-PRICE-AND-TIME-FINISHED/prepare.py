import json,hashlib,csv,base64,gzip
from pathlib import Path
q=Path('q0445'); d=q/'delivery'; prev=next((q/'inputs/dot-deliveries').glob('*0439*'))
sha=lambda b:hashlib.sha256(b).hexdigest()
idx=json.loads((q/'public-inputs.json').read_text())
for it in idx['files']:
 b=(q/'inputs'/it['path']).read_bytes()
 assert sha(b)==it['sha256'] and len(b)==it['bytes'],it
old=json.loads((prev/'RETRY-INDEX.json').read_text())
missing={r['name'] for r in csv.DictReader((prev/'RESULTS.tsv').open(),delimiter='\t') if r['status']=='NOT RUN'}
rows=[r for r in old if r['name'] in missing];assert len(rows)==92
rows=[r for r in rows if r['family']!='grant'];assert len(rows)==88
assert not any('decimal' in r['name'] or 'doubled' in r['name'] for r in rows)
arch={}
for name,b,h in json.loads(gzip.decompress(base64.b64decode(''.join(p.read_text().strip() for p in sorted(prev.glob('STARTS-*.gzip.b64')))))):
 raw=base64.b64decode(b);assert sha(raw)==h
 arch[Path(name).stem]=raw
for r in rows:
 b=arch[r['name']];assert sha(b)==r['sha256'] and len(b)==r['bytes'];(q/'starts'/(r['name']+'.json')).write_bytes(b)
(d/'INDEX.json').write_text(json.dumps(rows,indent=2)+'\n')
print('verified',len(idx['files']),'input paths and',len(rows),'missing starts')
