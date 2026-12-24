"""Replay old sealed plan with generic shape, distinct from prior semantic verdict."""
import pathlib,sys,json,collections,hashlib
root=pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0,str(root/'prior'));from reader import read
kind=sys.argv[1]
if kind=='blind500':
 sys.path.insert(0,str(root/'blind'));import attack
 p=root/'blind/PLAN.jsonl';assert attack.sha(p.read_bytes())=='45f30175c0ce26ef8b99d8a8e443c39a1c20260bf6a33d1f6648757a119e0d05'
 rows=[json.loads(l) for l in p.read_text().splitlines()];by=collections.defaultdict(list)
 for i,x in enumerate(rows):by[x['name'],x['observer']].append((i,x))
 lo=int(sys.argv[2]);hi=int(sys.argv[3])
 for n,o,b in attack.records():
  for i,x in by[n,o]:
   if not lo<=i<hi:continue
   c=attack.mutate(b,x['recipe']);assert attack.sha(c)==x['mutated_sha256']
   v,line,msg=read(b'',c,o);print(json.dumps(dict(id=i,category=x['category'],sha256=x['mutated_sha256'],shape=v,line=line)),flush=True)
elif kind=='blind600':
 sys.path.insert(0,str(root/'blind-reader'));from plan import specs
 p=root/'blind-reader/PLAN.jsonl';assert hashlib.sha256(p.read_bytes()).hexdigest()=='416035583aa2cf7b89d1bb87f84877cfd608f05f0b83cb0715f8a3bf13cae13b'
 rows=[json.loads(l) for l in p.open()];lo=int(sys.argv[2]);hi=int(sys.argv[3])
 for i,(x,s,b,o) in enumerate(specs()):
  assert x==rows[i]
  if not lo<=i<hi:continue
  v,line,msg=read(s,b,o);print(json.dumps(dict(id=i,category=x['category'],mutation=x['mutation'],sha256=x['record_sha256'],shape=v,line=line)),flush=True)
