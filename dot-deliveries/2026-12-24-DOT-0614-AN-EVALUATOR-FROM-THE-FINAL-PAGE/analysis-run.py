import ast,fcntl,hashlib,json,os,re,resource,selectors,signal,subprocess,tempfile,time,sys
from pathlib import Path
w=Path(sys.argv[1]);lock=Path(sys.argv[2]);model=Path(sys.argv[3]);script=Path(__file__).with_name('compare.py')
for n in ast.parse(script.read_text()).body:
 if isinstance(n,ast.FunctionDef) and n.name in ('limit','capture','summarize'):exec(compile(ast.Module(body=[n],type_ignores=[]),str(script),'exec'))
CAP=8*1024**2;ERR=1024**2;DEADLINE=15
sha=lambda b:hashlib.sha256(b).hexdigest()
def fail(*_):raise TimeoutError('lock wait')
signal.signal(signal.SIGALRM,fail)
for f in sorted((w/'analysis-controls').glob('*.json')):
 data=f.read_bytes(); d=json.loads(data)
 for o in ('ordinary','linked-exact'):
  with lock.open('rb') as l:
   try:signal.alarm(180);fcntl.flock(l,fcntl.LOCK_EX)
   finally:signal.alarm(0)
   try:
    cmds=[[str(w/'ref-build/evaluator'),d['batch']+'/'+d['start'],o,'program-stdin',str(len(data))],['perl',str(model),str(f),o]]
    val=[]
    for cmd in cmds:
     code,out,pref,why=capture(cmd,data);s=summarize(code,out,pref,why)
     if code==0 and not why:
      p=json.loads(out.splitlines()[-1])['projection'];s['small_result']=p.get('result')
     val.append(s)
    print(json.dumps({'start':d['start'],'sha256':sha(data),'observer':o,'reference':val[0], 'model':val[1]},separators=(',',':')),flush=True)
   finally:fcntl.flock(l,fcntl.LOCK_UN)
