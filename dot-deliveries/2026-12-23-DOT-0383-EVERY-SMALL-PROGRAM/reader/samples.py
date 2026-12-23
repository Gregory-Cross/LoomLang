import json,pathlib,subprocess,hashlib,time,resource,fcntl,tempfile
r=pathlib.Path.cwd();p=r/'q0383-reader';exe=r/'workshop-base356/build/evaluator';assert hashlib.sha256(exe.read_bytes()).hexdigest()=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
def D(params,root,sites):return dict(parameters=params,root=root,sites=sites)
def doc(key,defs):
 return {'batch':'dot0383','start':key,'context':{'admission':'K0','admission_map':'M0','build':'H0','descriptors':{'canonical':'E3','hash':'e72c0d21614c333e4a4f9c92c7f45d6eea9b1cce69246ea524d5b57d4b45e72e','profile':'a3b-pair'},'export':'b','program':key,'schedule':'no-external-interruption','scope':'serial-root'},'pool':{'z':0,'one':1,'two':2,'empty':['tuple',[]],'none':['case','option',2,0,'empty']},'admissions':{'h':'two'},'offered':['h'],'grant':{'W':10000,'C':10000},'declarations':[['c',2]],'program':{'entry':'main','definitions':defs},'selection':['main','entry',1],'builtin_pool':['empty','none']}
cases=[('reader-repeat',{'main':D(['p'],'s0',{'s0':['prim','add',['s1','s1']],'s1':['local','main.p']})},4,[32,3]),('reader-call',{'main':D(['p'],'s0',{'s0':['call','f',['s1']],'s1':['local','main.p']}),'f':D(['p'],'s0',{'s0':['local','f.p']})},2,[4,0]),('reader-unknown',{'main':D(['p'],'s0',{'s0':['local','main.absent']})},None,None),('sample',{'main':D(['p'],'s0',{'s0':['case_of','s1','c',[[0,'s3']],'s4'],'s1':['case','c',0,'s2'],'s2':['literal','one'],'s3':['local','main.s0.b0'],'s4':['literal','z']})},1,[6,2])]
def cap():resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_FSIZE,(8000000,8000000))
for n,defs,ex,paid in cases:(p/(n+'.json')).write_bytes(json.dumps(doc(n,defs),separators=(',',':')).encode())
(p/'INPUTS.sha256').write_text(''.join(hashlib.sha256((p/(n+'.json')).read_bytes()).hexdigest()+'  '+n+'.json\n' for n,*_ in cases))
for name,defs,expect,exp in cases:
 raw=(p/(name+'.json')).read_bytes()
 for observer in ('ordinary','linked-exact'):
  with open(r/'loom-workshop-r5/build.lock','r') as l,tempfile.TemporaryFile() as o,tempfile.TemporaryFile() as e:
   fcntl.flock(l,fcntl.LOCK_EX);t=time.monotonic()
   try:rc=subprocess.run([str(exe),'dot0383/'+name,observer,'program',raw.hex()],stdout=o,stderr=e,timeout=3,preexec_fn=cap).returncode
   except subprocess.TimeoutExpired:rc='timeout'
   o.seek(0);out=o.read();e.seek(0);err=e.read();fcntl.flock(l,fcntl.LOCK_UN)
  lines=[json.loads(x) for x in out.split(b'\n') if x] if rc==0 else []
  proj=next((x.get('projection') for x in reversed(lines) if x.get('kind')=='public-projection'),{})
  pri=[x for x in lines if x.get('kind')=='private-event'];paid=pri[-1].get('committed_pair') if pri else None
  print(json.dumps(dict(name=name,observer=observer,rc=rc,projection=proj,paid=paid,expected=expect,match=rc==2 if expect is None else rc==0 and proj.get('result')==expect and paid==exp,events=[(x.get('site'),x.get('visit'),x.get('requested')) for x in pri],structures=[(x.get('transition'),x.get('selection')) for x in lines if x.get('kind')=='private-structure'],bytes=len(out),sha=hashlib.sha256(out).hexdigest(),stderr=err.decode('utf8','replace'),seconds=round(time.monotonic()-t,6)),ensure_ascii=False),flush=True)
