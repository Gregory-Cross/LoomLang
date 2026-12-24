"""Bounded synthetic stream and ENOSPC-after-open controls; output digests only."""
import pathlib,tempfile,json,sys,os,errno,resource,builtins,time
import run_sheet as r
P=pathlib.Path
CHILD="""import sys,json
x=json.loads(sys.stdin.buffer.read());env=dict(batch=x['batch'],start=x['start'],observer=sys.argv[2]);ctx={**x['context'],'entry':x['program']['entry'],'grant':x['grant'],'offered':x['offered'],'selection':x['selection']}
def emit(o):sys.stdout.buffer.write((json.dumps(o,sort_keys=True,separators=(',',':'))+'\\n').encode())
if sys.argv[1]=='long':
 sys.stdout.buffer.write(b'{"x":"')
 for i in range(33):sys.stdout.buffer.write(b'x'*1000000)
 sys.stdout.buffer.write(b'"}\\n')
else:
 for i in range(20000):
  o='entry' if i==0 else 'r';loc=dict(definition='d',occurrence=o,site='d.'+o,visit=1 if i==0 else i)
  em=dict(**env,**loc,kind='private-event',event='entry' if i==0 else 'local',activation=None if i==0 else 1,phase='Commit',source={},fragments=[{'phase':'Commit'}],committed_prefix_before=i,committed_prefix_after=i+1,committed_pair=[i+1,0],terminal={'commit':dict(**loc,activation=1,commit_ordinal=i+1)},start_context=ctx)
  emit(em)
 emit(dict(**env,kind='public-projection',projection=dict(result=13,later_readable_state={},public_actions=[]),private_projection_accesses=[]))
"""
doc=dict(batch='stream',start='s',context=dict(admission='A',admission_map='M',build='B',descriptors=dict(canonical='K0',hash='H0',profile='a3b-pair'),export='b',program='P',scope='serial-root',schedule='no-external-interruption'),pool={'x':13},admissions={'h':'x'},offered=['h'],builtin_pool=[],grant={'W':30000,'C':0},declarations=[],program=dict(entry='d',definitions={'d':dict(parameters=['p'],root='r',sites={'r':['local','d.p']})}),selection=['d','r',1])
with tempfile.TemporaryDirectory() as t:
 t=P(t);f=t/'start.json';f.write_bytes(r.wire(doc));p=t/'child.py';p.write_text(CHILD)
 def run(mode,dest):return r.run(t/dest,f,'ordinary',[sys.executable,mode,'{observer}'],str(p))
 for mode in ('stream','long'):
  s,l=run(mode,mode);got=r.code(s);want=0 if mode=='stream' else 3
  print(json.dumps(dict(case=mode,record=s['record'],ending=s['ending'],lines=l.n,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,expected=want,pass_=got==want)),flush=True)
 # Fail the output write without consuming the real disk.
 class Broken:
  def __init__(self,f):self.f=f
  def __enter__(self):return self
  def __exit__(self,*a):self.f.close()
  def write(self,b):raise OSError(errno.ENOSPC,'injected stream ENOSPC')
  def flush(self):self.f.flush()
  def fileno(self):return self.f.fileno()
 def open_hook(path,mode,*a,**kw):
  f=builtins.open(path,mode,*a,**kw)
  return Broken(f) if P(path).name=='record.jsonl' and mode=='xb' else f
 r.open=open_hook
 try:
  try:run('stream','enospc');ok=False
  except (r.Bad,OSError):ok=not(t/'enospc'/'run.json').exists()
 finally:del r.open
 print(json.dumps(dict(case='stream-enospc',pass_=ok,detail='injected during stdout write, no sheet')),flush=True)
