import attack,collections,hashlib,json,pathlib,sys,time
root=attack.ROOT
# verifier must remain frozen; verify all sealed files without displaying source.
for l in (root/'FIRST-REPAIR.sha256').read_text().splitlines():
 h,p=l.split(maxsplit=1);assert attack.sha((root/p).read_bytes())==h,(p,'checker changed')
for l in (root/'blind/FROZEN.sha256').read_text().splitlines():
 h,p=l.split(maxsplit=1);assert attack.sha((root/'blind'/p).read_bytes())==h,(p,'attack changed')
sys.path.insert(0,str(root/'delivery'))
from reader import read
plans=[json.loads(l) for l in attack.PLAN.read_text().splitlines()]
by=collections.defaultdict(list)
for ix,x in enumerate(plans):by[x['name'],x['observer']].append((ix,x))
starts={}
for l in (attack.TEST/'starts.jsonl').open('rb'):
 x=json.loads(l);starts[x['start']]=l
out=root/'blind/RESULTS.jsonl'
old={json.loads(l)['id'] for l in out.read_text().splitlines()} if out.exists() else set()
limit=int(sys.argv[1]) if len(sys.argv)>1 else 500
count=0
with out.open('a') as f:
 for n,ob,r in attack.records():
  for ix,x in by[n,ob]:
   if ix in old:continue
   b=attack.mutate(r,x['recipe']);assert attack.sha(b)==x['mutated_sha256']
   # Compare only verdict. Never print returned diagnostics (can contain private fields).
   t=time.monotonic()
   try:
    result=read(starts[n],b,ob)
    v=result[0] if isinstance(result,(list,tuple)) else result
    s=str(v).upper()
    if s in ('YES','PASS','ACCEPT','ACCEPTED','TRUE'):status='ACCEPT'
    elif s in ('NO','FAIL','REJECT','REJECTED','FALSE'):status='REJECT'
    else:status='UNVERIFIED'
   except Exception as e:
    status='UNVERIFIED';s=type(e).__name__
   f.write(json.dumps(dict(id=ix,category=x['category'],mutated_sha256=x['mutated_sha256'],bytes=x['bytes'],status=status,verdict=s,time=round(time.monotonic()-t,6)))+'\n');f.flush()
   count+=1
   if count>=limit:break
  if count>=limit:break
print('this batch',count)
