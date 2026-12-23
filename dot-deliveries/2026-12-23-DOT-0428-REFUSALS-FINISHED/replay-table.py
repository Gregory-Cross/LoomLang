import pathlib,json,collections,sys
from checker import check
p=pathlib.Path(sys.argv[1]);docs={x['id']:x for x in map(json.loads,(p/'documents.jsonl').open())}
counts=collections.Counter()
for f in sorted((p/'runs').glob('*.jsonl')):
 for x in map(json.loads,f.open()):
  d=docs[x['id']];assert d['sha256']==x['sha256'];r=check(bytes.fromhex(d['raw_hex']),x['observer']);e=x['evaluator']['status'];want='PASS' if e=='RUN' else e
  counts[x['panel'],r['status'],e]+=1
  print(json.dumps(dict(id=x['id'],panel=x['panel'],observer=x['observer'],sha=x['sha256'],old=x['table'],new=r,evaluator=x['evaluator']),ensure_ascii=False,separators=(',',':')))
print('COUNTS',dict(counts),file=sys.stderr)
