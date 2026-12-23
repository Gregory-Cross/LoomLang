import json,pathlib,subprocess,hashlib,time,resource,fcntl,tempfile
r=pathlib.Path.cwd();p=r/'q0380-reader'
def D(params,root,sites):return dict(parameters=params,root=root,sites=sites)
main=D(['p'],'callf',{'callf':['call','f',['input','two','three']],'input':['local','main.p'],'two':['literal','two'],'three':['literal','three']})
f=D(['a','b','c'],'callg',{'callg':['call','g',['rb','ra','rc']],'rb':['local','f.b'],'ra':['local','f.a'],'rc':['local','f.c']})
g=D(['x','y','z'],'ret',{'ret':['local','g.x']})
def doc(L):
 return dict(batch='dot0380reader',start='L'+str(L),context=dict(admission='A',admission_map='M',build='B',descriptors=dict(canonical='K0',hash='H0',profile='a4-live'),export='b',program='tail-reader',schedule='no-external-interruption',scope='serial-root'),pool={'seven':7,'two':2,'three':3},admissions={'input':'seven'},offered=['input'],grant={'W':100,'C':100,'L':L},declarations=[],program={'entry':'main','definitions':{'main':main,'f':f,'g':g}},selection=['f','callg',1],builtin_pool=[])
def cap():resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_FSIZE,(8000000,8000000))
exes=[('scope','q0378/scope/build/evaluator','b93955bfd66d41213fc58de1297a654a3cf7a539df7c52a504367fa6d10223a1'),('last','q0378/last/build/evaluator','bec1a889ce33d5c31c277f859099708d44f716bdbbcbce2cfd3189ad43cf530c')]
for L in (12,17):
 raw=json.dumps(doc(L),separators=(',',':')).encode();(p/('L'+str(L)+'.json')).write_bytes(raw)
for name,exe,eh in exes:
 assert hashlib.sha256((r/exe).read_bytes()).hexdigest()==eh
 for L in (12,17):
  raw=(p/('L'+str(L)+'.json')).read_bytes()
  with open(r/'loom-workshop-r5/build.lock','r') as l,tempfile.TemporaryFile() as o,tempfile.TemporaryFile() as e:
   fcntl.flock(l,fcntl.LOCK_EX);t=time.monotonic()
   try:rc=subprocess.run([str(r/exe),'dot0380reader/L'+str(L),'ordinary','program-stdin',str(len(raw))],input=raw,stdout=o,stderr=e,timeout=12,preexec_fn=cap).returncode
   except subprocess.TimeoutExpired:rc='timeout'
   o.seek(0);b=o.read();e.seek(0);err=e.read();fcntl.flock(l,fcntl.LOCK_UN)
  lines=[json.loads(x) for x in b.split(b'\n') if x] if rc==0 else []
  proj=next((x.get('projection') for x in reversed(lines) if x.get('kind')=='public-projection'),{})
  pri=[x for x in lines if x.get('kind')=='private-event']; live=[(x.get('site'),f) for x in pri for f in x.get('fragments',[]) if f.get('phase')=='LiveCheck']
  print(json.dumps(dict(arm=name,L=L,rc=rc,projection=proj,paid=pri[-1].get('committed_pair') if pri else None,live=live,bytes=len(b),sha=hashlib.sha256(b).hexdigest(),stderr=err.decode('utf8','replace'),seconds=round(time.monotonic()-t,6)),ensure_ascii=False),flush=True)
