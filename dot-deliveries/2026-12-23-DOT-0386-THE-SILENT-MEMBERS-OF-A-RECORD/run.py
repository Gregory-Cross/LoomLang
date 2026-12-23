"""Replay shape checker against sealed records; draw fresh purchases from held labels and varying grants/schedules.
No external source reads or scripts. Draws are reproducible (seed explicit).
"""
import sys,json,random,resource,subprocess,tempfile,base64,lzma,hashlib,copy
from pathlib import Path
from collections import Counter
from stored import banks,e3,parse,sha
from checker import check
def enc(x):return json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()
def audit(inp,out):
 c=Counter()
 with out.open('wb') as f:
  for label,d,raw,tag,obs in banks(inp):
   a=parse(raw);flag=e3(d,a)
   if not flag or a is None:c[(tag,'excluded-nonE3-or-invalid')]+=1;continue
   for i,x in enumerate(a):
    try:r=check(x)
    except Exception as exc:r={'errors':[['$','checker-exception',repr(exc)]],'open':[]}
    c[(tag,'error' if r['errors'] else 'open' if r['open'] else 'shape-pass')]+=1
    if r['errors'] or r['open']:f.write(enc([label,i,tag,r])+b'\n')
 print(dict((str(k),v) for k,v in c.items()),flush=True)
 return c
def build_plan(inp):
 pool={}; rng=random.Random(38620261223)
 # only complete right stored source docs with actual E3 projection and legal admitted events. preserve written order from decoded JSON.
 for label,d,raw,tag,obs in banks(inp):
  a=parse(raw)
  if not d or tag!='right' or not a or not e3(d,a) or a[-1].get('kind')!='public-projection':continue
  key=sha(enc(d));pool.setdefault(key,(d,a,label))
 pool=list(pool.values());print('template docs',len(pool),flush=True)
 plan=[]
 for i in range(3000):
  d,a,label=pool[i%len(pool)] if i<len(pool)*2 else rng.choice(pool);d=copy.deepcopy(d)
  d['batch']='DOT0386';d['start']='draw'+str(i);d['context']['program']='P'+str(i)
  events=[x for x in a if x.get('kind')=='private-event']
  grant=d.get('grant',{});w=grant.get('W',0);c=grant.get('C',0)
  mode=i%10
  if mode<3:d['grant']={'W':100000+int(rng.random()*1000),'C':10000+rng.randrange(100)}
  elif mode<6:d['grant']={'W':rng.randrange(max(1,w+2)),'C':rng.randrange(max(1,c+2))}
  elif mode==6:d['grant']={'W':100000,'C':0}
  elif mode==7:d['grant']={'W':0,'C':10000}
  elif mode==8:d['grant']={'W':0}
  else:d['grant']={'W':100000,'C':10000}
  d['context']['schedule']='no-external-interruption'
  if events:
   x=rng.choice(events);target=[x['definition'],x['occurrence'],x['visit']];d['selection']=target
   if mode in (1,2,9):d['context']['schedule']={'selection':target,'after':('before-quote','hold','commit')[i%3],'cause':'draw-host'}
  plan.append({'index':i,'source':label,'observer':'ordinary' if i%2==0 else 'linked-exact','document':d})
 return plan
def actual(exe,d,obs):
 with tempfile.TemporaryFile() as f,tempfile.TemporaryFile() as g:
  code=None;error=None
  try:p=subprocess.run([str(exe),d['batch']+'/'+d['start'],obs,'program',enc(d).hex()],stdout=f,stderr=g,timeout=3,close_fds=False);code=p.returncode
  except subprocess.TimeoutExpired:error='timeout'
  f.seek(0);g.seek(0);a=f.read(8000001);b=g.read(8000001)
  if len(a)>8000000 or len(b)>8000000:error='stream-cap'
  if code is not None and code<0:error='signal:'+str(code)
 return a,b,code,error
if __name__=='__main__':
 mode=sys.argv[1];inp=Path(sys.argv[2]);out=Path(sys.argv[3])
 resource.setrlimit(resource.RLIMIT_AS,(1073741824,)*2);resource.setrlimit(resource.RLIMIT_FSIZE,(8000001,)*2);resource.setrlimit(resource.RLIMIT_CORE,(0,0))
 if mode=='stored':audit(inp,out)
 elif mode=='plan':
  p=build_plan(inp);out.write_bytes(lzma.compress(b'\n'.join(map(enc,p))+b'\n',preset=1))
 elif mode=='draw':
  exe=Path(sys.argv[4]).resolve();p=Path(sys.argv[5]);i0,i1=map(int,sys.argv[6:8]);plan=[json.loads(x) for x in lzma.open(p)]
  with lzma.open(out/f'raw-{i0}.xz','wb',preset=1) as f,(out/f'rows-{i0}.jsonl').open('wb') as g:
   for x in plan[i0:i1]:
    a,b,code,err=actual(exe,x['document'],x['observer']);rs=parse(a);errs=opens=0;bad=[];shape=0
    if rs is not None:
     for i,r in enumerate(rs):
      try:v=check(r)
      except Exception as exc:v={'errors':[['$','checker-exception',repr(exc)]],'open':[]}
      errs+=len(v['errors']);opens+=len(v['open']);shape+=not v['errors'] and not v['open']
      if v['errors'] or v['open']:bad.append([i,v])
    row={'index':x['index'],'exit':code,'error':err,'records':len(rs) if rs is not None else None,'shape-pass':shape,'errors':errs,'open':opens,'bad':bad,'sha256':sha(a),'stderr_sha256':sha(b)}
    g.write(enc(row)+b'\n');f.write(enc([x['index'],base64.b64encode(a).decode(),base64.b64encode(b).decode(),code,err])+b'\n')
  print('done',i0,i1,flush=True)
