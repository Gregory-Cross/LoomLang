import pathlib,json,fcntl
from capture64 import capture,sha
p=pathlib.Path('q0413');src=p/'short-historical'
rows=[json.loads(l)for l in (p/'runs/other.jsonl').open()]
def differences(a,b,path=''):
 if type(a)!=type(b):yield path,a,b;return
 if isinstance(a,dict):
  for k in a.keys()|b.keys():
   if k not in a or k not in b:yield path+'/'+k,a.get(k,'<absent>'),b.get(k,'<absent>')
   else:yield from differences(a[k],b[k],path+'/'+k)
 elif isinstance(a,list):
  if len(a)!=len(b):yield path+'/length',len(a),len(b)
  for i,(x,y)in enumerate(zip(a,b)):yield from differences(x,y,path+'/'+str(i))
 elif a!=b:yield path,a,b
with open('loom-workshop-r5/build.lock','a')as lk:
 fcntl.flock(lk,fcntl.LOCK_EX)
 bad={(x['name'],x['observer'])for x in map(json.loads,(p/'runs/normalized-diff.jsonl').open())if not x['normalized_exact_bytes']}
 for r in [x for x in rows if x['card']=='0411'and (x['name'],x['observer'])in bad]:
  f=next(src.glob('*/'+r['name']+'.json'));b=f.read_bytes();d=json.loads(b);o=r['observer']
  a,x,y=capture(p/'build/evaluator',[d['batch']+'/'+d['start'],o,'program-stdin',str(len(b))],b,5)
  old=(f.parent/(f.stem+'-'+o+'.jsonl')).read_bytes();assert sha(x)==r['stdout_sha256']
  diff=[]
  for i,(l,m)in enumerate(zip(old.splitlines(),x.splitlines())):
   if l==m:continue
   for path,u,v in differences(json.loads(l),json.loads(m)):
    diff.append(dict(line=i,path=path,old=str(u)[:160],new=str(v)[:160]))
    if len(diff)>=8:break
   if len(diff)>=8:break
  print(json.dumps(dict(name=r['name'],observer=o,differences=diff),ensure_ascii=False))
