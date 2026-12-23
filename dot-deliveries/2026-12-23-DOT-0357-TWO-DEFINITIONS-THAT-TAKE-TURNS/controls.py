import json,pathlib,sys,copy,subprocess,tempfile,fcntl,resource,hashlib,importlib.util
from machines import machines,compile,path,delta
q=pathlib.Path(sys.argv[1]);d=q/'delivery';exe=sys.argv[2];lock=sys.argv[3]
assert hashlib.sha256(pathlib.Path(exe).read_bytes()).hexdigest()=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
p=json.loads((q/'model.jsonl').read_text().splitlines()[0]);a,b=p['arms'];doc=json.loads((d/'M00-dispatch.json').read_text())
cases=[]
for axis in ('W','C'):
 x=copy.deepcopy(doc);x['start']='control-'+axis;x['grant'][axis]=a[axis];cases.append((x,axis,None))
m=machines()[0];m['n']=0;m['id']='zero-turn'
source=next((q/'inputs').rglob('2026-12-23-DOT-0344-AN-EVALUATOR-FROM-THE-TEXT-ON-LIVE-MEMORY'))/'model.py'
spec=importlib.util.spec_from_file_location('draft0344',source);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
for mode in ('mutual','dispatch'):
 x=compile(m,mode);md=copy.deepcopy(x);md['grant']['L']=10_000_000; r=mod.Model(md).run()
 x['grant']={'W':r['paid'][0],'C':r['paid'][1]};cases.append((x,None,r['peak']))
def cap():resource.setrlimit(resource.RLIMIT_AS,(1024**3,1024**3));resource.setrlimit(resource.RLIMIT_FSIZE,(8_000_000,8_000_000))
for x,axis,peak in cases:
 raw=(json.dumps(x,separators=(',',':'))+'\n').encode();(d/(x['start']+'.json')).write_bytes(raw)
 with open(lock,'rb') as l:
  fcntl.flock(l,fcntl.LOCK_EX)
  r=subprocess.run([exe,'DOT0357/'+x['start'],'ordinary','program-stdin',str(len(raw))],input=raw,capture_output=True,timeout=5,preexec_fn=cap)
  fcntl.flock(l,fcntl.LOCK_UN)
 last=json.loads(r.stdout.splitlines()[-1])['projection']
 print(json.dumps(dict(id=x['start'],grant=x['grant'],draft_peak=peak,exit=r.returncode,projection=last,sha256=hashlib.sha256(r.stdout).hexdigest(),stderr=r.stderr.decode(),expected_axis=axis)))
 assert r.returncode==0 and not r.stderr and (last.get('stop',{}).get('axis')==('work' if axis=='W' else 'construction') if axis else last['result']==0)
