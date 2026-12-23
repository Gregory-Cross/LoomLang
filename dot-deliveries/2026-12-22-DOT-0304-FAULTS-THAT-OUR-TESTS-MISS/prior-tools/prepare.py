import json, pathlib, hashlib
p=pathlib.Path('q0304/inputs/dot-deliveries')
out=pathlib.Path('q0304/bank-precheck/starts');out.mkdir()
def each(paths):
 rows={}
 for f in paths:
  for l in f.read_bytes().splitlines(keepends=True):
   d=json.loads(l)
   k=d['start'];assert k not in rows,k
   rows[k]=(d,l)
 return rows
result=[]
for n,count in [(281,1215),(282,100)]:
 b=next(p.glob(f'*-DOT-{n:04}-*'))
 docs=each(sorted(b.glob('DOCUMENTS-*.jsonl')) if n==281 else [b/'STARTS.jsonl'])
 ans=each(sorted(b.glob('ANSWERS-*.jsonl')))
 assert len(docs)==len(ans)==count and docs.keys()==ans.keys()
 for k,(d,l) in sorted(docs.items()):
  assert '/' not in k
  id=f'{n:04}-{k}';(out/(id+'.json')).write_bytes(l)
  answer=ans[k][0]
  result.append(dict(id=id,bank=n,start=k,sha256=hashlib.sha256(l).hexdigest(),bytes=len(l),key=(d.get('fixture_key') or d['batch']+'/'+d['start'])+('/'+d['reading'] if 'reading' in d else ''),answer=answer))
pathlib.Path('q0304/bank-precheck/index.json').write_text(json.dumps(result,ensure_ascii=False)+'\n')
print(len(result))
