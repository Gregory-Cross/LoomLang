import pathlib,hashlib,json,csv,re,collections
p=pathlib.Path(__file__).resolve().parent.parent
m=dict(re.findall(r'^\| `([^`]+)` \| `([0-9a-f]{64})` \|',(p/'card.md').read_text(),re.M))
files=json.loads((p/'public-inputs.json').read_text())['files'];seen={}
for f in files:
 d=(p/'inputs'/f['path']).read_bytes()
 assert hashlib.sha256(d).hexdigest()==f['sha256'] and len(d)==f['bytes'];seen[f['path']]=f['sha256']
assert all(seen[x]==h for x,h in m.items())
print(len(m), 'listed; ', len(files),'supplied verified')
a=(p/'delivery/FROZEN-CASES.tsv').read_bytes(); b=(p/'reader/CASES.tsv').read_bytes();assert a==b
for k in ('FROZEN-CASES.tsv','CASES.tsv'):
 rows=list(csv.DictReader((p/'delivery'/k).open(),delimiter='\t'))
 assert len(rows)==18 and len({r['ID'] for r in rows})==18 and all(None not in r for r in rows)
 print(k,collections.Counter(r['Mark'] for r in rows),hashlib.sha256((p/'delivery'/k).read_bytes()).hexdigest())
assert (p/'reader.md').read_bytes()==(p/'delivery/READER.md').read_bytes()
