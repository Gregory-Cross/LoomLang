import hashlib,json,pathlib,csv,collections,re
p=pathlib.Path(__file__).resolve().parent.parent
m=dict(re.findall(r'^\| `([^`]+)` \| `([0-9a-f]{64})` \|',(p/'card.md').read_text(),re.M))
f=json.loads((p/'public-inputs.json').read_text())['files']; seen={}
for z in f:
 d=(p/'inputs'/z['path']).read_bytes(); assert len(d)==z['bytes'] and hashlib.sha256(d).hexdigest()==z['sha256']; seen[z['path']]=z['sha256']
assert all(seen[x]==h for x,h in m.items())
print(f'inputs: {len(m)}/{len(m)} listed; {len(f)}/{len(f)} supplied')
for rnd,k,o,x in [(1,12,6,6),(2,6,3,3)]:
 a=p/f'delivery/KEY-R{rnd}.tsv'; rows=list(csv.DictReader(a.open(),delimiter='\t'))
 assert collections.Counter(r['Truth'] for r in rows)=={'K':k,'O':o,'F':x}
 b=(p/f'round{rnd}/STATEMENTS.md').read_text()
 for r in rows: assert r['ID']+'. '+r['Statement'] in b
 print(f'round {rnd}: {len(rows)} rows, K/O/F = {k}/{o}/{x}; key and exact statement text matched')
for f in (p/'delivery').glob('FREEZE-R*.sha256'):
 for l in f.read_text().splitlines():
  h,n=l.split(maxsplit=1); q=p.parent/n
  assert hashlib.sha256(q.read_bytes()).hexdigest()==h
 print(f.name,'all bound bytes exact')
