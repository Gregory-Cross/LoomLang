"""Small gallery-style Fermat witness wrapper. Linux reference author evidence only."""
import argparse,json,pathlib,hashlib,subprocess,tempfile,resource,fcntl
from checkers import start
p=argparse.ArgumentParser();p.add_argument('evidence');p.add_argument('--evaluator',required=True);p.add_argument('--lock',required=True);p.add_argument('--work',type=int,default=10**10);p.add_argument('--construction',type=int,default=10**10)
a=p.parse_args()
def finish(status,reason,paid=None):
    print(json.dumps({'status':status,'reason':reason,'paid':paid},ensure_ascii=False,separators=(',',':')))
    print({'SHOWN':'This witness refutes the stated conjecture.','NOT_SHOWN':'This evidence does not establish a refutation.','NOT_A_QUESTION':'Not within the offered question domain.','UNKNOWN':'Incomplete or unbound observation; no mathematical verdict.'}[status])
    raise SystemExit(0 if status=='SHOWN' else 1)
def is_nat(x):return type(x)is int and x>=0
try:
    evidence=json.loads(pathlib.Path(a.evidence).read_text())
    if set(evidence)!= {'question','evidence'} or set(evidence['question'])!={'m'} or set(evidence['evidence'])!={'factors'}:finish('NOT_A_QUESTION','schema')
    m=evidence['question']['m'];fs=evidence['evidence']['factors']
    if not is_nat(m) or type(fs)is not list or len(fs)!=2 or not all(map(is_nat,fs)) or min(a.work,a.construction)<0:finish('NOT_A_QUESTION','natural fields and two factors required')
except (OSError,ValueError,TypeError,KeyError):finish('NOT_A_QUESTION','schema/read')
exe=pathlib.Path(a.evaluator)
if hashlib.sha256(exe.read_bytes()).hexdigest()!='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad':finish('UNKNOWN','binary mismatch')
d=start('fermat',[m,*fs],'visitor',False,a.work,a.construction);data=json.dumps(d,ensure_ascii=False,separators=(',',':')).encode()
def limits():
    resource.setrlimit(resource.RLIMIT_AS,(1073741824,)*2)
    resource.setrlimit(resource.RLIMIT_FSIZE,(8000001,)*2)
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
with open(a.lock,'ab') as lock,tempfile.TemporaryFile() as f,tempfile.TemporaryFile() as g:
    fcntl.flock(lock,fcntl.LOCK_EX)
    try:r=subprocess.run([str(exe.resolve()),d['batch']+'/'+d['start'],'ordinary','program-stdin',str(len(data))],input=data,stdout=f,stderr=g,timeout=5,preexec_fn=limits)
    except (OSError,subprocess.TimeoutExpired):finish('UNKNOWN','timeout/launch')
    finally:fcntl.flock(lock,fcntl.LOCK_UN)
    if r.returncode!=0 or f.tell()>8000000 or g.tell()!=0:finish('UNKNOWN','stream/tool limit or diagnostic')
    f.seek(0)
    try:
      lines=[json.loads(x) for x in f];end=lines[-1]
      if end['kind']!='public-projection' or any(x.get('batch')!=d['batch'] or x.get('start')!=d['start'] or x.get('observer')!='ordinary' for x in lines):finish('UNKNOWN','record binding or missing projection')
      v=end['projection'].get('result');paid=[sum(x['event_debit'][i] for x in lines if x['kind']=='private-event')for i in range(2)]
      if type(v)is not int or v not in (0,1,2):finish('UNKNOWN','cut or unexpected result')
      finish({0:'NOT_A_QUESTION',1:'NOT_SHOWN',2:'SHOWN'}[v],'complete Linux E3 purchase',paid)
    except (IndexError,ValueError,KeyError,TypeError):finish('UNKNOWN','record decode')
