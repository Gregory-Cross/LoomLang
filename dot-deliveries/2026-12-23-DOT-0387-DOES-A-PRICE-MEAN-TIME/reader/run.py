import json,pathlib,subprocess,tempfile,fcntl,resource,hashlib,time,statistics
r=pathlib.Path.cwd();p=r/'q0387-reader';exe=r/'workshop-base356/build/evaluator';assert hashlib.sha256(exe.read_bytes()).hexdigest()=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
def D(params,root,sites):return dict(parameters=params,root=root,sites=sites)
def doc(fam,n):
 if fam=='rules':
  f={'parameters':['p'],'rules':[{'patterns':[['con','option',0,[]]],'body':'s'+str(i)} for i in range(n)]+[{'patterns':[['var','v']],'body':'tail'}],'sites':{**{'s'+str(i):['literal','zero'] for i in range(n)},'tail':['local','f.r'+str(n)+'.v']}}
  defs={'main':D(['x'],'callf',{'callf':['call','f',['a']],'a':['local','main.x']}),'f':f}
 else:
  defs={'main':D(['x'],'t',{'t':['tuple',['s'+str(i) for i in range(n)]],**{'s'+str(i):['local','main.x'] for i in range(n)}})}
 return dict(batch='DOT0387-reader',start=fam+str(n),context=dict(admission='A',admission_map='M',build='B',descriptors=dict(canonical='K0',hash='H0',profile='a3b-pair'),export='b',program='price-time-reader',schedule='no-external-interruption',scope='serial-root'),pool={'zero':0,'one':1,'seven':7},admissions={'input':'seven' if fam=='rules' else 'one'},offered=['input'],grant={'W':1000000,'C':1000000},declarations=[],program={'entry':'main','definitions':defs},selection=['main','entry',1],builtin_pool=[])
def cap():resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_FSIZE,(8<<20,8<<20))
for fam in ('rules','tuple'):
 for n in (10,50,100,200,400,800):
  d=doc(fam,n);raw=json.dumps(d,separators=(',',':')).encode();(p/(d['start']+'.json')).write_bytes(raw)
  for rep in range(3):
   with open(r/'loom-workshop-r5/build.lock','r') as l,tempfile.TemporaryFile() as o,tempfile.TemporaryFile() as e:
    fcntl.flock(l,fcntl.LOCK_EX);t=time.monotonic()
    try:rc=subprocess.run([str(exe),d['batch']+'/'+d['start'],'ordinary','program-stdin',str(len(raw))],input=raw,stdout=o,stderr=e,timeout=3,preexec_fn=cap).returncode
    except subprocess.TimeoutExpired:rc='timeout'
    elapsed=time.monotonic()-t;o.seek(0);b=o.read();e.seek(0);err=e.read();fcntl.flock(l,fcntl.LOCK_UN)
   lines=[json.loads(x) for x in b.split(b'\n') if x] if rc==0 else []
   pri=[x for x in lines if x.get('kind')=='private-event'];paid=pri[-1].get('committed_pair') if pri else None
   expected=[4,0] if fam=='rules' else [3*n+2,n+1]
   print(json.dumps(dict(family=fam,n=n,rep=rep,rc=rc,paid=paid,expected=expected,match=rc==0 and paid==expected,bytes=len(b),sha=hashlib.sha256(b).hexdigest(),input_sha=hashlib.sha256(raw).hexdigest(),elapsed=round(elapsed,6),stderr=err.decode('utf8','replace')[:100]),ensure_ascii=False),flush=True)
