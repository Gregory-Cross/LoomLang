"""Frozen synthetic control families; no actual personal starts or records."""
import contextlib,errno,hashlib,io,json,os,pathlib,signal,subprocess,sys,tempfile,threading
import run_sheet as r
P=pathlib.Path
CHILD='''import json,sys,pathlib,time,os,signal
mode=sys.argv[1];raw=sys.stdin.buffer.read();d=json.loads(raw)
env=dict(batch=d['batch'],start=d['start'],observer=sys.argv[2])
ctx={**d['context'],'entry':d['program']['entry'],'grant':d['grant'],'offered':d['offered'],'selection':d['selection']}
def line(x):return (json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False)+'\\n').encode()
def ev(o,op,a,i):
 loc=dict(definition='d',occurrence=o,site='d.'+o,visit=1)
 commit=dict(**loc,activation=1,commit_ordinal=i)
 return dict(**env,**loc,kind='private-event',start_context=ctx,event=op,activation=a,phase='Commit',source={},fragments=[{'phase':'Commit'}],committed_prefix_before=i-1,committed_prefix_after=i,committed_pair=[i,0],terminal={'commit':commit})
entry=ev('entry','entry',None,1);event=ev('r','local',1,2)
p=dict(result=d['pool']['x'],later_readable_state={},public_actions=[])
if sys.argv[2]=='linked-exact':p.update(selected_debit=[1,0],available=[1,0])
proj=dict(**env,kind='public-projection',projection=p,private_projection_accesses=[])
if mode in ('source-swap','saved-swap'):pathlib.Path(sys.argv[3]).write_bytes(raw.replace(b'13',b'14'))
if mode=='self-change':pathlib.Path(__file__).open('a').write('# changed\\n')
if mode=='empty3':sys.exit(3)
if mode=='silent2':sys.exit(2)
if mode=='refusal':print('document refused: invalid input',file=sys.stderr);sys.exit(2)
if mode=='resource2':print('out of storage',file=sys.stderr);sys.exit(2)
if mode=='signal':os.kill(os.getpid(),signal.SIGTERM)
if mode=='timeout':time.sleep(2)
if mode=='partial':sys.stdout.buffer.write(line(entry)+line(event));sys.exit(3)
if mode=='wrong-label':event['batch']='other'
if mode=='no-context':del event['start_context']
if mode=='no-grant':del event['start_context']['grant']
if mode=='wrong-grant-type':event['start_context']['grant']['W']=True
if mode=='cut':
 event['terminal']={'stop':{'axis':'work'}};event['phase']='WorkCheck';event['committed_prefix_after']=1;event['committed_pair']=[1,0]
 p.pop('result');p['stop']={'axis':'work'}
if mode in ('stop','guard'):
 cause=d['context']['schedule']['cause'] if mode=='stop' else 'stack guard'
 event['terminal']={'stop':{'cause':cause,'after':'hold'}};event['phase']='HostStop';event['committed_prefix_after']=1;event['committed_pair']=[1,0]
 p.pop('result');p['stop']={'cause':cause}
if mode=='unmatched':p.pop('result');p['failure']={'held':[],'payload':{'definition':'f','arguments':[1]}};event['event']='call'
if mode=='preentry':
 sys.stdout.buffer.write(line(dict(**env,kind='pre-entry',report=dict(category='configuration',cause='missing-required-grant',detail='missing-required-grant',phase='pre-entry',subject={'kind':'program','program':'P'},locus={'kind':'export','export':'b'}))));sys.exit(0)
structure=dict(**env,kind='private-structure',start_context=ctx,definition='d',occurrence='r',site='d.r',activation=1,transition='rule-selection',selection='unmatched',failure={'definition':'f'},committed_prefix=2,available=[0,0])
if mode=='missing-terminal':event.pop('terminal')
if mode in ('stop-then-result','stop-then-event'):
 event['terminal']={'stop':{'axis':'work'}};event['phase']='WorkCheck';event['committed_prefix_after']=1
if mode=='malformed-event':event.pop('event')
if mode=='paid-cut':
 event['terminal']['stop']={'axis':'work'};p.pop('result');p['stop']={'axis':'work'}
if mode=='prefix-rewind':event['committed_prefix_before']=0;event['committed_prefix_after']=1;event['terminal']['commit']['commit_ordinal']=1
if mode=='open-analysis-cut':
 event['terminal']={'stop':{'axis':'work'}};event['phase']='WorkCheck';event['committed_prefix_after']=1;event['committed_pair']=[1,0];p.pop('result');p['stop']={'axis':'work'}
if mode=='diagnostic-exit0':print('fatal: run aborted',file=sys.stderr)
if mode=='descendant':
 import subprocess
 subprocess.Popen([sys.executable,'-c','import time;time.sleep(2)'])
if mode=='wrong-scope':
 event['terminal']={'stop':{'axis':'work'}};event['phase']='WorkCheck';event['committed_prefix_after']=1;event['committed_pair']=[1,0];p.pop('result');p['stop']={'axis':'work'}
if mode=='scheduled-no-stage':
 event['terminal']['stop']={'cause':'owner-stop','after':'commit'};p.pop('result');p['stop']={'cause':'owner-stop'}
if event.get('terminal',{}).get('stop'):
 z=event['terminal']['stop'];z.update({k:event[k] for k in ('definition','occurrence','site','visit')})
 if 'axis' in z:z.update(limiting_scope='other' if mode=='wrong-scope' else 'serial-root',phase=event['phase'])
 else:
  edge=z['after'];event['requested']=[1,0];z.update(phase='HostStop',committed_prefix=event['committed_prefix_after'],committed_pair=event['committed_pair'],outstanding_at_stop=[1,0] if edge=='hold' else [0,0])
  if edge!='before-quote' and mode!='scheduled-no-stage':z['scheduled_stage']='after_commit' if edge=='commit' else 'after_full_hold'

analysis=dict(**env,kind='private-structure',start_context=ctx,definition='d',occurrence='a',site='d.a',activation=1,visit=1,transition='analysis-enter',committed_prefix=1,available=[1,0])
b=line(entry)+(line(analysis) if mode in ('open-analysis-result','open-analysis-cut') else b'')+line(event)+(line(structure) if mode=='unmatched' else line(ev('r','local',1,3)) if mode=='stop-then-event' else b'')+line(proj)
if mode=='duplicate':b=b.replace(b'"batch":',b'"batch":"q","batch":',1)
if mode=='nonobject':b=b'[]\\n'+line(proj)
if mode=='missing-lf':b=b[:-1]
if mode=='crlf-record':b=b.replace(b'\\n',b'\\r\\n')
if mode=='empty0':b=b''
if mode=='after-terminal':b+=line(event)
if mode=='whole3':sys.stdout.buffer.write(b);sys.exit(3)
sys.stdout.buffer.write(b)
'''
def doc():
 return dict(batch='toy',start='s',context=dict(admission='A',admission_map='M',build='B',descriptors=dict(canonical='K0',hash='H0',profile='a3b-pair'),export='b',program='P',scope='serial-root',schedule='no-external-interruption'),pool={'x':13},admissions={'h':'x'},offered=['h'],builtin_pool=[],grant={'W':2,'C':0},declarations=[],program=dict(entry='d',definitions={'d':dict(parameters=['p'],root='r',sites={'r':['local','d.p']})}),selection=['d','r',1])
results=[]
def save(label,ok,detail=''):
 results.append(dict(case=label,passed=bool(ok),detail=detail));print(json.dumps(results[-1]),flush=True)
def run(f,s,script,mode='normal',args=(),obs='ordinary',timeout=60):
 return r.run(f,s,obs,[sys.executable,mode,'{observer}',*map(str,args)],str(script),timeout)
def check(f,script=None,mode='normal',timeout=60):
 buf=io.StringIO()
 try:
  with contextlib.redirect_stdout(buf):rc=r.check(f,[sys.executable,mode,'{observer}'] if script else None,str(script) if script else None,timeout)
  return rc,buf.getvalue()
 except (r.Bad,ValueError,OSError) as e:return 1,str(e)
def failure(fn):
 try:fn();return False
 except (r.Bad,OSError,ValueError):return True
with tempfile.TemporaryDirectory() as t:
 root=P(t);script=root/'child.py';script.write_text(CHILD)
 def setup(label,raw=None):
  start=root/(label+'.json');start.write_bytes(r.wire(doc()) if raw is None else raw);return root/label,start
 def mode(label,expect,which=None,obs='ordinary'):
  f,s=setup(label);sh,lines=run(f,s,script,which or label,obs=obs);rc,msg=check(f);save(label,sh['ending']==expect and rc==r.code(sh),f"{sh['ending']},check={rc},contexts={lines.contexts}")
  return f,s,sh
 f,s=setup('source-swap');old=s.read_bytes();sh,ln=run(f,s,script,'source-swap',[s]);save('source-swap',s.read_bytes()!=old and (f/'start.json').read_bytes()==old and sh['start']==r.digest_bytes(old) and check(f)[0]==0)
 f,s=setup('saved-swap');save('saved-swap',failure(lambda:run(f,s,script,'saved-swap',[f/'start.json'])) and not (f/'run.json').exists())
 f,s=setup('self-change');alter=root/'alter.py';alter.write_text(CHILD);save('self-change',failure(lambda:run(f,s,alter,'self-change')) and not (f/'run.json').exists())
 f,s=setup('arbitrary-build');p=subprocess.run([sys.executable,str(P(r.__file__)),'run',str(f),str(s),'ordinary','--build',str(script),'--',sys.executable],stdout=subprocess.PIPE,stderr=subprocess.PIPE);save('arbitrary-build',p.returncode!=0 and not (f/'run.json').exists())
 f,s=setup('different-build');sh,_=run(f,s,script);other=root/'another.py';other.write_text(CHILD+'\n# another build\n');rc,msg=check(f,other);save('different-build',rc==0 and 'DIFFERENT build' in msg and 'not been proved' in msg)
 for label,expect in [('empty3','incomplete'),('silent2','incomplete'),('refusal','document-refusal'),('partial','incomplete'),('wrong-label','incomplete'),('no-context','incomplete'),('no-grant','incomplete'),('duplicate','incomplete'),('nonobject','incomplete'),('missing-lf','incomplete'),('crlf-record','incomplete')]:
  mode(label,expect)
 f,s=setup('crlf-start',json.dumps(doc(),indent=1).replace('\n','\r\n').encode()+b'\r\n');raw=s.read_bytes();sh,_=run(f,s,script);save('crlf-start',sh['ending']=='result' and (f/'start.json').read_bytes()==raw and check(f,script)[0]==0)
 f,s=setup('crlf-sheet');run(f,s,script);p=f/'run.json';p.write_bytes(p.read_bytes().replace(b'\n',b'\r\n'));save('crlf-sheet',check(f)[0]==1)
 f,s=setup('changed-record');run(f,s,script);p=f/'record.jsonl';p.write_bytes(p.read_bytes()+b'\n');save('changed-record',check(f)[0]==1)
 f,s=setup('disk-full');old=r.os.link
 def enospc(*args):raise OSError(errno.ENOSPC,'injected final publication failure')
 r.os.link=enospc
 try:save('disk-full',failure(lambda:run(f,s,script)) and not(f/'run.json').exists(),'injected ENOSPC at atomic publication')
 finally:r.os.link=old
 f,s=setup('concurrent');out=[]
 def worker():
  try:run(f,s,script);out.append('winner')
  except (r.Bad,OSError):out.append('loser')
 ts=[threading.Thread(target=worker) for _ in range(2)]
 for a in ts:a.start()
 for a in ts:a.join()
 save('concurrent',sorted(out)==['loser','winner'] and check(f)[0]==0)
 # Additional terminal, transport and refusal controls.
 for label,expect in [('normal','result'),('cut','cut'),('preentry','pre-entry'),('unmatched','unmatched'),('guard','incomplete'),('resource2','incomplete'),('empty0','incomplete'),('whole3','incomplete'),('after-terminal','incomplete'),('wrong-grant-type','incomplete'),('missing-terminal','incomplete'),('malformed-event','incomplete'),('stop-then-result','incomplete'),('stop-then-event','incomplete'),('diagnostic-exit0','incomplete'),('paid-cut','incomplete'),('prefix-rewind','incomplete'),('open-analysis-result','incomplete'),('open-analysis-cut','incomplete'),('wrong-scope','incomplete')]:mode(label,expect)
 f,s=setup('scheduled');d=doc();d['context']['schedule']={'selection':['d','r',1],'after':'hold','cause':'owner-stop'};s.write_bytes(r.wire(d));sh,_=run(f,s,script,'stop');save('scheduled-stop',sh['ending']=='stop' and check(f)[0]==0)
 f,s=setup('scheduled-no-stage');d=doc();d['context']['schedule']={'selection':['d','r',1],'after':'commit','cause':'owner-stop'};s.write_bytes(r.wire(d));sh,_=run(f,s,script,'scheduled-no-stage');save('scheduled-no-stage',sh['ending']=='incomplete' and check(f)[0]==3)
 if os.name!='nt':
  f,s=setup('descendant');import time;t0=time.monotonic();sh,_=run(f,s,script,'descendant',timeout=.2);save('descendant',sh['ending']=='incomplete' and sh['timed_out'] and time.monotonic()-t0<1.5 and check(f)[0]==3)
 f,s=setup('timeout');sh,_=run(f,s,script,'timeout',timeout=.1);save('timeout',sh['ending']=='incomplete' and sh['timed_out'] and check(f)[0]==3)
 if os.name!='nt':
  f,s=setup('signal');sh,_=run(f,s,script,'signal');save('signal',sh['ending']=='incomplete' and sh['exit']==-signal.SIGTERM and check(f)[0]==3)
 f,s=setup('existing-user-file');f.mkdir();(f/'record.jsonl').write_bytes(b'not ours');save('existing-user-file',failure(lambda:run(f,s,script)) and (f/'record.jsonl').read_bytes()==b'not ours')
 f,s=setup('matching-incomplete');run(f,s,script,'partial');rc,msg=check(f,script,'partial');save('matching-incomplete',rc==3 and 'match' in msg and 'not been proved' in msg)
 f,s=setup('linked');sh,_=run(f,s,script,obs='linked-exact');save('linked-exact',sh['ending']=='result' and check(f)[0]==0)
# no raw captures leave the temporary test directory
assert all(x['passed'] for x in results),[x for x in results if not x['passed']]
