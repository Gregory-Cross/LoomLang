import pathlib,json,hashlib,sys,re,resource,fcntl,os,subprocess,time,shutil,importlib.util
Q=pathlib.Path(__file__).resolve().parent.parent;I=Q/'inputs';D=Q/'delivery';W=Q/'work';W.mkdir(exist_ok=True);G=Q/'blind-goods'
resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30));resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_FSIZE,(16<<20,16<<20))
sha=lambda b:hashlib.sha256(b).hexdigest()
H=next((I/'dot-deliveries').glob('*0302*'))
sys.path.insert(0,str(I/'compiler/m2/machine'))
from a1_bundle import bundle
from a1_emit import emit,prepare
# only reviewed build and run helper definitions from bound 0468 script, not its old panel or external inputs.
s=(next((I/'dot-deliveries').glob('*0468*'))/'panel.py').read_text()
part=s[s.index('env={'):s.index("check=load('peer468'")]
# reference build not needed; strip its loading dependency but keep compiler helper.
part=part.replace("refmod=load('ref455',I/'reference/ocaml/run.py')","")
part=part.replace("str(Q),'q0468'","str(Q),'q0473'")
# stdout raw never serialized, no firstdiff snippets in public outputs.
exec(part)
shim=W/'shim';shim.mkdir(exist_ok=True)
for n in ('windows.h','io.h'):shutil.copyfile(H/'compiler'/n,shim/n)
lock=(Q.parent/'loom-workshop-r5/build.lock').open('a+')
def mutate(g,key,n):
 s=g.decode();pat=r'^(\w+) loom_a1_'+key+r'\[(\d+)\]=\{0\};\n';m=re.search(pat,s,re.M);old=int(m[2]);typ=m[1]
 if n: s=s[:m.start()]+f'{typ} loom_a1_{key}[{n}]={{0}};\n'+s[m.end():]
 else:s=s[:m.start()]+s[m.end():]
 # image columns known; use split with {NULL,NULL} temporary to preserve index.
 p=re.search(r'^static const image program=\{(.*)\};$',s,re.M);a=p[1].replace('{NULL,NULL}','REPORTPAIR').split(',')
 col={'tickets':6,'sets':12,'positions':13,'subjects':27}[key];assert a[col]==str(old),(key,col,a)
 a[col]=str(n)
 if n==0:
  assert key!='tickets';ptr={'sets':10,'positions':11,'subjects':26}[key];assert a[ptr]=='loom_a1_'+key;a[ptr]='NULL'
 image=','.join(a).replace('REPORTPAIR','{NULL,NULL}');return (s[:p.start(1)]+image+s[p.end(1):]).encode()
for stem in ('depth-nested-62','depth-nested-63'):
 b=(G/(stem+'.json')).read_bytes();basegood=(G/(stem+'.c')).read_bytes();units,_=bundle(b,'production',None,0);_,offer,_=prepare(b,'ordinary')
 def run(src):
  fcntl.flock(lock,fcntl.LOCK_EX)
  try:
   ca,img=comp(src,units)
   if ca['exit']!=0:return dict(compile=ca['exit'],status='COMPILE_REFUSED')
   a,out=command([str(img)],img.parent,8,offer,True)
   return dict(exit=a['exit'],status=a['status'],sha256=a['sha256'],bytes=a['bytes'],lines=a['lines'],terminal=complete(a,out),source_sha256=sha(src))
  finally:fcntl.flock(lock,fcntl.LOCK_UN)
 good=run(basegood);print(json.dumps(dict(stem=stem,case='baseline',**good)),flush=True)
 for key in ('tickets','sets','positions','subjects'):
  m=re.search(rb'loom_a1_'+key.encode()+rb'\[(\d+)\]=',basegood);hi=int(m[1]);lo=0 if key=='tickets' else -1
  observed={}
  def f(n):
   if n not in observed:
    r=run(mutate(basegood,key,n));r['equal']=all(r.get(x)==good.get(x) for x in ('exit','sha256','bytes','lines')); observed[n]=r
    print(json.dumps(dict(stem=stem,case=key,n=n,**r)),flush=True)
   return observed[n]['equal']
  assert f(hi)
  while hi-lo>1:
   n=(hi+lo)//2
   if f(n):hi=n
   else:lo=n
  if hi>0:f(hi-1)
  print(json.dumps(dict(stem=stem,table=key,peak=hi,minus1=observed.get(hi-1))),flush=True)
