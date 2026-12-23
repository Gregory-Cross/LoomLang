"""Separate frozen fresh-lock retry of exactly the three small E3 timeouts."""
import pathlib,fcntl,json,sys
from replay import capture,sha,chunks
from checker import make_start
from panel import fromjson
p=pathlib.Path(sys.argv[1]);lockpath=pathlib.Path(sys.argv[2]);out=pathlib.Path(sys.argv[3]);out.mkdir()
assert sha(p.read_bytes())=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
data={r['id']:r for r in chunks('CERTIFICATES')}
pred={(x['id'],x['edition']):x for x in json.load(open(pathlib.Path(__file__).resolve().parent/'PREDICTIONS.json'))}
with (out/'retry.jsonl').open('x') as f:
 for name in ('p47','p107','p151'):
  d=make_start(fromjson(data[name]['input']),name,3);raw=(json.dumps(d,separators=(',',':'))+'\n').encode()
  with open(lockpath,'a+b') as l:
   fcntl.flock(l,fcntl.LOCK_EX)
   try:r,_=capture([str(p.resolve()),d['batch']+'/'+name,'ordinary','program-stdin',str(len(raw))],raw,4)
   finally:fcntl.flock(l,fcntl.LOCK_UN)
  pr=pred[name,3];r.update(id=name,edition=3,n=data[name]['n'],observer='ordinary',input_sha256=sha(raw),retry_budget_seconds=4)
  r['matches']=r.get('status')==pr['status'] and r.get('paid')==pr['paid'] and r.get('events')==pr['events'] and r.get('result')==pr['result']
  f.write(json.dumps(r,ensure_ascii=False)+'\n');print(name,r['status'],r.get('paid'),r.get('events'),r['matches'],flush=True)
