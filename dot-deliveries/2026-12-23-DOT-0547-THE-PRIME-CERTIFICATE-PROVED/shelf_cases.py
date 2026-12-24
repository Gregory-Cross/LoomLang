"""Exact shelf answers plus malformed Value-level controls; no raw records retained."""
import sys,pathlib,json,runpy,subprocess,resource,hashlib,fcntl
root=pathlib.Path(sys.argv[1]);exe=pathlib.Path(sys.argv[2]);lock=sys.argv[3]
r=runpy.run_path(str(root/'examples/run.py'));folder=root/'examples/08-prime-proof-tree';p=json.loads((folder/'program.json').read_text())
def cap():resource.setrlimit(resource.RLIMIT_AS,(1<<32,1<<32))
def run(kind,x,name):
 doc,b,_=r['make_start'](p,kind,x)
 with open(lock,'w') as f:
  fcntl.flock(f,fcntl.LOCK_EX)
  out=subprocess.run([str(exe),doc['batch']+'/'+doc['start'],'ordinary','program-stdin',str(len(b))],input=b,capture_output=True,timeout=30,preexec_fn=cap)
 if out.returncode or out.stderr:
  print(json.dumps(dict(name=name,status='abort',code=out.returncode,stderr_sha256=hashlib.sha256(out.stderr).hexdigest())));return None,None
 end,paid,ev=r['observe'](out.stdout,doc)
 print(json.dumps(dict(name=name,status='result' if 'result' in end else 'nonreturn',ending=end.get('result',next(iter(end))),paid=paid,events=ev,bytes=len(out.stdout),sha256=hashlib.sha256(out.stdout).hexdigest())),flush=True)
 return end.get('result'),paid
for a in json.loads((folder/'answers.json').read_text()):
 raw=(folder/a['input']).read_bytes();assert hashlib.sha256(raw).hexdigest()==a['sha256']
 e,paid=run('prime',json.loads(raw),a['input'])
 assert e==a['ending']['result'] and paid==a['paid']
def tag(n,j,p):return dict(case=n,number=j,payload=p)
L=tag('pcert',0,[])
cases=[4,[],[4],[4,tag('claim',0,L),0],[4,tag('claim',0,tag('pcert',0,0))],[4,tag('claim',1,[2,2])],[4,tag('claim',2,[])],[4,tag('prime',0,[])],[tag('truth',0,[]),tag('claim',0,L)],[4,tag('claim',0,tag('pcert',1,[0,[]]))],[2,tag('claim',0,tag('pcert',0,[0]))]]
for j,x in enumerate(cases):
 e,_=run('value',dict(data=x,grant=dict(W=1000000,C=1000000)),f'malformed-{j}')
 assert e!='prime.0(⟨⟩)'
