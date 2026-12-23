import pathlib,json,subprocess,hashlib,time,resource,fcntl,tempfile
r=pathlib.Path.cwd();p=r/'q0381-reader';exe=r/'q0373/build-draft/build2/evaluator'
assert hashlib.sha256(exe.read_bytes()).hexdigest()=='8c273672173e14c2f5b393a74d2acec6d8576d7261010aee520a9848a8b201a7'
def doc(key,sites,root):
 return dict(batch='dot0381reader',start=key,context=dict(admission='A',admission_map='M',build='B',descriptors=dict(canonical='K0',hash='H0',profile='a4-pair'),export='b',program='xor-reader',schedule='no-external-interruption',scope='serial-root'),pool={'six':6,'five':5},admissions={'input':'six'},offered=['input'],grant={'W':1000,'C':1000},declarations=[],program={'entry':'main','definitions':{'main':dict(parameters=['x'],root=root,sites=sites)}},selection=['main',root,1],builtin_pool=[])
direct={'res':['prim','xor',['a','b']],'a':['local','main.x'],'b':['literal','five']}
abl={'res':['prim','sub',['orr','andd']],'orr':['prim','or',['oa','ob']],'andd':['prim','and',['aa','ab']],'oa':['local','main.x'],'ob':['literal','five'],'aa':['local','main.x'],'ab':['literal','five']}
cases=[('xor',doc('xor',direct,'res'),[40,2]),('ablated',doc('ablated',abl,'res'),[116,8])]
def cap():resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_FSIZE,(8000000,8000000))
for name,d,exp in cases:
 raw=json.dumps(d,separators=(',',':')).encode();(p/(name+'.json')).write_bytes(raw)
(p/'INPUTS.sha256').write_text(''.join(hashlib.sha256((p/(n+'.json')).read_bytes()).hexdigest()+'  '+n+'.json\n' for n,_,_ in cases))
for name,d,exp in cases:
 raw=(p/(name+'.json')).read_bytes()
 with open(r/'loom-workshop-r5/build.lock','r') as l,tempfile.TemporaryFile() as o,tempfile.TemporaryFile() as e:
  fcntl.flock(l,fcntl.LOCK_EX);t=time.monotonic()
  try:rc=subprocess.run([str(exe),d['batch']+'/'+d['start'],'ordinary','program-stdin',str(len(raw))],input=raw,stdout=o,stderr=e,timeout=12,preexec_fn=cap).returncode
  except subprocess.TimeoutExpired:rc='timeout'
  o.seek(0);b=o.read();e.seek(0);err=e.read();fcntl.flock(l,fcntl.LOCK_UN)
 lines=[json.loads(x) for x in b.split(b'\n') if x] if rc==0 else []
 proj=next((x.get('projection') for x in reversed(lines) if x.get('kind')=='public-projection'),{})
 pri=[x for x in lines if x.get('kind')=='private-event']
 paid=pri[-1].get('committed_pair') if pri else None
 print(json.dumps(dict(name=name,rc=rc,projection=proj,paid=paid,expected=exp,match=rc==0 and proj.get('result')==3 and paid==exp,events=len(pri),bytes=len(b),sha=hashlib.sha256(b).hexdigest(),stderr=err.decode('utf8','replace'),seconds=round(time.monotonic()-t,6)),ensure_ascii=False),flush=True)
