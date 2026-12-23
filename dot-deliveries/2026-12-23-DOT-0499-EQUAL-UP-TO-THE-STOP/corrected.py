import harness as h
h.work=h.root/"correction-work";h.work.mkdir(exist_ok=True)
import json, pathlib, re, time, fcntl
from a1_bundle import generated,finish
from collections import Counter
def getdoc(k,n,v=0):
 d=json.loads(h.doc('compare' if k.startswith('cmp') else 'sub' if k.startswith('sub') else 'tuple' if k in ('get','rules','reports') else k, max(n,1),v))
 if k.startswith('cmp'):
  bit=n-1 if k=='cmp-first' else n//2 if k=='cmp-mid' else 0
  d['pool']={'a':2**n+(0 if k=='cmp-equal' else 2**bit),'b':2**n}
  if k=='cmp-equal':
   d['pool']={'a':2**n};d['program']['definitions']['d']['sites']={'a':['local','d.p'],'r':['prim','compare',['a','a']]}
 elif k.startswith('sub'):
  d['pool']={'a':2**n,'b':2**(n-(2 if k=='sub2' else 1))}
 elif k=='get':
  sites={f'x{i}':['local','d.p'] for i in range(n)}
  sites['t']=['tuple',list(sites)];sites['i']=['literal','index'];sites['r']=['get','t','i']
  d['pool']['index']=v;d['program']['definitions']['d']['sites']=sites
 elif k=='rules':
  d['declarations']=[['a',n]];d['pool']['x']=['case','a',n,v%n,'a']
  d['program']['definitions']['d']['sites']={'s':['literal','x'],'r':['call','f',['s']]}
  d['program']['definitions']['f']={'parameters':['p'],'rules':[{'patterns':[['con','a',i,[['var','v']]]],'body':f'b{i}'} for i in range(n-1)]+[{'patterns':[['var','v']],'body':f'b{n-1}'}],'sites':{f'b{i}':['local',f'f.r{i}.v'] for i in range(n)}}
 elif k=='reports':
  d['grant'].pop('W',None)
 d['start']=f'{k}-{n}-{v}'
 return d
def ser(d):return json.dumps(d,separators=(',',':')).encode()
def row_facts(lines,p):
 return {'exit':p.returncode,'bytes':len(p.stdout),'lines':len(lines),'sha256':h.sha(p.stdout),'max_line':max(map(len,lines),default=0),'stderr':p.stderr.decode(errors='replace')[:150]}
def frame(raw):
 # GCC .su units from generated C; static/dynamic bounded only. Non-emitted inline functions cannot be measured by this recipe.
 b=h.work/'c'; fs={}
 for p in b.glob('*program*.su'):
  for line in p.read_text().splitlines():
   a=line.split('\t')
   if len(a)!=3:continue
   f=a[0].rsplit(':',1)[-1].split('.')[0]
   if f in generated(raw) and a[2]=='static':fs[f]=max(fs.get(f,0),int(a[1])+8)
 try:
  _,m=finish(raw,'production',None,fs,0);return {'status':'Linux-conditional accepted','max':max(fs.values()),'B':m['B']}
 except Exception as e:return {'status':'Linux-conditional refusal or missing measurement','reason':str(e)[:130],'max':max(fs.values(),default=0)}
def one(ref,d,tag):
 raw=ser(d); key=d['batch']+'/'+d['start']
 with open(h.lock,'a') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX)
  try: exe=h.compile_bundle(raw);f=frame(raw);err=''
  except Exception as e:exe=None;f={'status':'NOT RUN'};err=str(e)[:150]
  for ob in ('ordinary','linked-exact'):
   r={'key':key,'tag':tag,'observer':ob,'sha':h.sha(raw),'frame':f}
   try:
    rp=h.run([ref,key,ob,'program-stdin',len(raw)],ref.parent,12,raw);a=rp.stdout.splitlines(keepends=True);r['reference']=row_facts(a,rp)
    if exe is None:r['error']=err
    else:
     _,o,_=h.prepare(raw,ob);cp=h.native(exe,o);b=cp.stdout.splitlines(keepends=True);r['native']=row_facts(b,cp)
     j=0
     while j<min(len(a),len(b)) and a[j]==b[j]: j+=1
     r.update(prefix_lines=j,prefix_bytes=sum(map(len,a[:j])),prefix_sha=h.sha(b''.join(a[:j])),equal=rp.returncode==cp.returncode==0 and rp.stdout==cp.stdout and bool(a))
     # first nonmatching events and tails private, not published
     if not r['equal']:
      for label,arr in [('ref',a),('native',b)]:
       for where,line in [('first',arr[j] if j<len(arr) else b''),('last',arr[-1] if arr else b'')]:
        if tag=='limits':(h.work/f'{d["start"]}-{ob}-{label}-{where}.raw').write_bytes(line)
        r[label+'_'+where+'_sha']=h.sha(line);r[label+'_'+where+'_bytes']=len(line)

   except Exception as e:r['error']=str(e)[:150]
   print(json.dumps(r),flush=True)
if __name__=='__main__':
 with open(h.lock,'a') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX);ref=h.build_ref()
 for k,ns in [('depth',[63,64,65,66,127,128,129])]:
  for n in ns:one(ref,json.loads(h.doc(k,n)), 'limits')
 for k in ('cmp-equal','cmp-first','cmp-mid','cmp-low','sub1','sub2'):
  for n in (32,33,64,65):one(ref,getdoc(k,n),'controls')
 for n,v in [(8,7),(8,8),(8,16),(0,0)]:one(ref,getdoc('get',n,v),'controls')
 for n in (3,8,40):
  for v in (0,n//2,n-1):one(ref,getdoc('rules',n,v),'controls')
 rng=h.random.Random(499);start=time.monotonic()
 for i in range(600):
  if time.monotonic()-start>360:break
  k=rng.choice(['cmp-equal','cmp-first','cmp-mid','cmp-low','sub1','sub2','rules','get']); n=rng.randrange(3,25);v=rng.randrange(n)
  d=getdoc(k,n,v);d['start']+=f'-draw{i}'
  sites=d['program']['definitions']['d']['sites'];order=list(sites);rng.shuffle(order);d['program']['definitions']['d']['sites']={s:sites[s] for s in order}
  if i%3==0:d['context']['schedule']={'selection':['d','r',1],'after':rng.choice(['before-quote','hold','commit']),'cause':'timer'}
  one(ref,d,'draw')
