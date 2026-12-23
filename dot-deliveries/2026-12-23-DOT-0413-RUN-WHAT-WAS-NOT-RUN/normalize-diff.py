"""After-reveal exact comparison for current E3 interned field removal, not original-byte agreement."""
import pathlib,json,fcntl
from capture64 import capture,sha
p=pathlib.Path('q0413');src=p/'short-historical'
rows=[json.loads(l)for l in (p/'runs/other.jsonl').open()]
def remove(v,count):
 if isinstance(v,dict):
  d={}
  for k,x in v.items():
   if k=='interned'and x is False:count[0]+=1
   else:d[k]=remove(x,count)
  return d
 if isinstance(v,list):return [remove(x,count)for x in v]
 return v
with open('loom-workshop-r5/build.lock','a')as lk:
 fcntl.flock(lk,fcntl.LOCK_EX)
 for r in [x for x in rows if x['card']=='0411'and not x['same_bytes']]:
  f=next(src.glob('*/'+r['name']+'.json'));b=f.read_bytes();d=json.loads(b);o=r['observer']
  a,x,y=capture(p/'build/evaluator',[d['batch']+'/'+d['start'],o,'program-stdin',str(len(b))],b,15)
  old=(f.parent/(f.stem+'-'+o+'.jsonl')).read_bytes();assert sha(x)==r['stdout_sha256']
  cnt=[0];new=b''.join((json.dumps(remove(json.loads(l),cnt),ensure_ascii=False,separators=(',',':'))+'\n').encode()for l in old.splitlines())
  print(json.dumps(dict(name=r['name'],observer=o,removed_false_interned=cnt[0],normalized_exact_bytes=new==x,original_exact=False,current_sha256=sha(x),old_sha256=sha(old)),ensure_ascii=False))
