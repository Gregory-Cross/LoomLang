from corners import *
from starts import *
import resource,fcntl,subprocess,time,base64,gzip
exe=Q.parent/'workshop-base356/build/evaluator';lock=Q.parent/'loom-workshop-r5/build.lock'
assert sha(exe.read_bytes())=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
def cap():
 resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_FSIZE,(8000000,8000000))
def panels():
 for key,s,r,p in cases():yield key,s,r,p
 a=load(folder('0361')/'LIBRARY.json');b=lib_new(a)
 z=lambda n:Case('zrow',0,n) if n>=0 else Case('zrow',1,-n-1)
 cases2=[('frac_magpack',(z(-2),3)),('frac_z_add',(z(3),z(-2))),('frac_z_cmp',(z(3),z(-2))),('frac_z_main',(Case('qcmd',0,z(2)),)),('frac_z_mul',(z(-2),z(3))),('frac_z_neg',(z(3),)),('frac_z_size',(z(-2),)),('frac_z_sub',(z(3),z(-2)))]
 for i,(n,vs) in enumerate(cases2):
  for vtag,args in [('valid',vs),('fallback',(7,)+vs[1:])]:
   for mode,d in [('old',a),('new',b)]:
    key=f'L{i+1:02}-{vtag}-{mode}';s=start(library_wrapper(d,n),args,key);r,p,e,_=modelstart(s);assert e is None
    yield key,s,r,p[:2]
 seen=set()
 for k,name,s in gallery():
  if k in seen:continue
  seen.add(k)
  for mode,d in [('old',s),('new',checker_new(s))]:
   key=f'G-{k}-{mode}';d['batch']='D0382';d['start']=key;d['grant']={'W':1000000,'C':1000000};r,p,e,_=modelstart(d);assert e is None
   yield key,d,r,p[:2]
def encode(s):return (json.dumps(s,ensure_ascii=False,separators=(',',':'))+'\n').encode()
def archive(key,n,b):
 z=gzip.compress(b,mtime=0);files=[]
 for i in range(0,len(z),65000):
  k=f'{key}-{n}-{i//65000:02}.gz.b64';(P/'captures'/k).write_bytes(base64.b64encode(z[i:i+65000])+b'\n');files.append(k)
 return {'bytes':len(b),'sha256':sha(b),'parts':files,'gz_sha256':sha(z)}
if __name__=='__main__':
 (P/'captures').mkdir(exist_ok=True)
 panel=list(panels())
 with open(P/'NATIVE-PREDICTIONS.jsonl','w') as f:
  for key,s,r,p in panel:print(json.dumps({'key':key,'input_sha':sha(encode(s)),'result':r,'paid':p}),file=f)
 with open(P/'NATIVE.jsonl','w') as f:
  for key,s,r,p in panel:
   b=encode(s)
   with open(lock,'a') as l:
    fcntl.flock(l,fcntl.LOCK_EX)
    with open(Q/'native.out','w+b') as o,open(Q/'native.err','w+b') as e:
     t=time.monotonic()
     try:st=subprocess.run([str(exe),s['batch']+'/'+s['start'],'ordinary','program-stdin',str(len(b))],input=b,stdout=o,stderr=e,preexec_fn=cap,timeout=12).returncode
     except subprocess.TimeoutExpired:st='TIMEOUT'
     sec=time.monotonic()-t;o.seek(0);e.seek(0);raw=o.read();err=e.read()
    fcntl.flock(l,fcntl.LOCK_UN)
   try:lines=[json.loads(l) for l in raw.splitlines()]
   except ValueError:lines=[]
   proj=lines[-1].get('projection',{}) if lines else {};events=[x for x in lines if x.get('kind')=='private-event'];last=events[-1] if events else {}
   sel=[x for x in lines if x.get('structure')=='rule-selection' or x.get('event')=='rule-selection' or x.get('kind')=='private-structure' and 'selected_rule' in x]
   got=proj.get('result');got=str(got) if type(got)==int else got
   exact=st==0 and not err and lines and lines[-1].get('kind')=='public-projection' and got==r and last.get('committed_pair')==p and (got is not None or ('stop'in proj or 'failure'in proj))
   row={'key':key,'status':st,'seconds':round(sec,6),'result':proj,'paid':last.get('committed_pair'),'site':last.get('site'),'request':last.get('requested'),'deficits':last.get('deficits'),'exact':bool(exact),'selections':sel if key[0] in 'SC' else len(sel),'input':archive(key,'input',b),'output':archive(key,'out',raw),'error':archive(key,'err',err)}
   print(json.dumps(row,ensure_ascii=False,separators=(',',':')),file=f,flush=True)
   print(key,st,got,last.get('committed_pair'),exact,err[:200],flush=True)
