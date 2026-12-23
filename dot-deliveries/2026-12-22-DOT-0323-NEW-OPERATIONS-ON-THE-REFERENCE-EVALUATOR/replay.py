"""Capped exact prior-bank patched/peer capture, one process per record; no rerun of a patched result."""
from bank import *
import os,signal,resource,subprocess,tempfile,time,fcntl,argparse,collections
MEM=1<<30;CAP=128*1024*1024
LOCK=pathlib.Path(os.environ.get('LOOM_LOCK','/tmp/not-set'))
PEER=next((D.parent/'inputs/cloud-deliveries').glob('*last*/evaluator/e4.mjs')).resolve()
assert sha(PEER.read_bytes())=='48ac1bf19d14dad53e8ed7204c6cb4ecbb1e325d5e68523e01fff0a5869c409b'
def caps():
 resource.setrlimit(resource.RLIMIT_AS,(MEM,MEM));resource.setrlimit(resource.RLIMIT_FSIZE,(CAP+1,CAP+1));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
def sk(row):
 if row['kind']=='private-event':
  k=['kind','activation','definition','occurrence','site','event','visit','phase','event_debit','requested','deficits','balances_before','committed_pair','committed_prefix_before','committed_prefix_after','settled','holds_reached','holds_consumed','holds_released','attempted_debit','debit_attempted','outstanding']
  v={a:row[a] for a in k if a in row}
  q=['phase','requested','pair','unreserved','debit','affordable','work_affordable','construction_affordable','deficit','construction','widths']
  v['fragment_skeleton']=[{a:x[a] for a in q if a in x} for x in row.get('fragments',[])]
  return v
 if row['kind']=='private-structure':
  k=['kind','activation','definition','occurrence','site','transition','visit','committed_prefix','available','subject_prefix_before','branch_position','rule','phase']
  v={a:row[a] for a in k if a in row}
  if 'selection' in row:
   s=row['selection'];v['selection']=s if type(s)==str else {a:s[a] for a in ['kind','position','body'] if a in s}
  if 'selected' in row:v['selected_rule']=row['selected'].get('rule')
  return v
 if row['kind']=='public-projection':return {'kind':'public-projection','projection':row['projection']}
 return {'kind':row['kind']}
def inspect(f):
 hh=hashlib.sha256();skeleton=hashlib.sha256();f.seek(0);n=0;paid=[0,0];commits=0;lines=0;pre=0;proj=[];err=None;cum_ok=True;lastkind=None
 for l in f:
  hh.update(l);n+=len(l)
  if err:continue
  try:
   if not l.endswith(b'\n'):raise ValueError('missing LF')
   row=json.loads(l);lines+=1;lastkind=row['kind'];skeleton.update((json.dumps(sk(row),sort_keys=True,separators=(',',':'))+'\n').encode())
   if row['kind']=='private-event':
    x,y=row['event_debit'];paid[0]+=x;paid[1]+=y
    commits+=row['committed_prefix_after']-row['committed_prefix_before']
    cum_ok&=(paid==row['committed_pair'] and commits==row['committed_prefix_after'])
   elif row['kind']=='public-projection':proj.append(row['projection'])
   elif row['kind']=='pre-entry':pre+=1
  except (ValueError,KeyError,TypeError) as ex:err=type(ex).__name__+':'+str(ex)[:120]
 return dict(stdout_sha=hh.hexdigest(),stdout_bytes=n,paid=paid,events=commits,lines=lines,pre_entry=pre,projection=proj[0] if len(proj)==1 and lastkind=='public-projection' else None,projection_count=len(proj),cum_ok=cum_ok,parse_error=err,skeleton_sha=skeleton.hexdigest())
def proc(args,raw):
 # One process, actual per-child max RSS from wait4, not cumulative siblings.
 tin=tempfile.TemporaryFile();tout=tempfile.TemporaryFile();terr=tempfile.TemporaryFile()
 tin.write(raw);tin.seek(0);t=time.monotonic();code=None;fault=None;rss=None;cpu=None
 try:
  p=subprocess.Popen(args,stdin=tin,stdout=tout,stderr=terr,preexec_fn=caps)
  while True:
   z,st,ru=os.wait4(p.pid,os.WNOHANG)
   if z:
    code=os.waitstatus_to_exitcode(st);rss=ru.ru_maxrss;cpu=ru.ru_utime+ru.ru_stime;p.returncode=code;break
   if time.monotonic()-t>=30:
    p.kill();_,st,ru=os.wait4(p.pid,0);p.returncode=os.waitstatus_to_exitcode(st);code=p.returncode;rss=ru.ru_maxrss;cpu=ru.ru_utime+ru.ru_stime;fault='timeout';break
   time.sleep(.005)
 except OSError as e:fault='launch-'+str(e.errno)
 elapsed=time.monotonic()-t
 out=inspect(tout)
 terr.seek(0);h=hashlib.sha256();n=0
 for c in iter(lambda:terr.read(65536),b''):h.update(c);n+=len(c)
 terr.seek(0);diag=terr.read(2000).decode('utf8','replace')
 for s in [str(D.parent),str(PEER),str(pathlib.Path(args[0]).resolve())]:diag=diag.replace(s,'[local]')
 if out['stdout_bytes']>CAP or n>CAP:fault='stream-cap'
 elif code is not None and code<0 and fault is None:fault='signal-'+str(-code)
 elif code==4 and fault is None:fault='build-limit-exit4'
 out.update(exit=code,incomplete=fault,wall_s=round(elapsed,6),rss_kib=rss,cpu_s=cpu,stderr_sha=h.hexdigest(),stderr_bytes=n,diagnostic=diag if code or fault else None)
 tin.close();terr.close();tout.seek(0)
 return out,tout
def evalrow(r,exe,arm,keep=False):
 b=raw(r);doc=json.loads(b);key=r['key'];obs=r['observer']
 argv=[str(exe),doc['batch']+'/'+doc['start'],obs,'program-stdin',str(len(b))] if arm=='patched' else ['node','--jitless','--max-old-space-size=128',str(PEER),obs]
 v,f=proc(argv,b)
 p=v['projection'];actual=p.get('result') if p else None
 if v['incomplete']:outcome='incomplete'
 elif v['exit']!=0:outcome='diagnostic' if v['exit']==2 else 'tool-error'
 elif v['parse_error'] or not v['cum_ok'] or p is None:outcome='bad-record'
 else:outcome='return' if 'result' in p else 'stop' if 'stop' in p else 'failure' if 'failure' in p else 'unknown'
 price=v['paid']+[v['events']]
 linked=[p.get('selected_debit'),p.get('available')] if p and obs=='linked-exact' else None
 good=outcome=='return' and actual==r['expected'] and price==r['price']
 if r.get('peer_linked') is not None:good=good and linked==r['peer_linked']
 ret=dict(card=r['card'],kind=r['kind'],key=key,observer=obs,category=r['category'],cohort=r['cohort'],arm=arm,doc_sha=r['sha256'],expected=r['expected'],expected_price=r['price'],actual=actual,outcome=outcome,matched=good,peer_pass=r['peer_pass'],peer_sha=r.get('peer_sha'),peer_bytes=r.get('peer_bytes'),peer_wall=r.get('peer_wall'),linked=linked,**v)
 if keep and v['incomplete'] is None and v['stdout_bytes']<=CAP:
  # Scratch only; published excerpts of relevant lines generated separately.
  folder=D.parent/'captures';folder.mkdir(exist_ok=True)
  name=capname(r,arm);q=folder/name;q.write_bytes(f.read());assert sha(q.read_bytes())==v['stdout_sha']
 f.close();return ret
def capname(r,arm):return str(r['card'])+'-'+r['kind']+'-'+r['key'].replace('/','_')+'-'+r['observer']+'-'+arm+'.jsonl'
def plan():
 return lines(D,'PLAN-*.jsonl')
def selector(rr):
 # Exact predeclared categories shortest by E, plus explicit primitive cases/p2/unknown17 incl linked.
 def order(r):return r['price'][2],id(r)
 selected={}
 for k in ['integer','fraction','system','polynomial','gcd','prime']:
  x=min([r for r in rr if r['kind']==k and r['peer_pass']],key=order);selected[id(x)]=x
 for r in rr:
  if r['kind']=='primitive' or r['kind']=='prime' and r['key'] in ('p2','unknown17','p7'):selected[id(r)]=r
 # positive 1-term and negative input demonstrations for correct/false checks; shortest representative.
 for k,ops in [('integer',['mul','div']),('fraction',['mul','div']),('polynomial',['sos','ns','mul']),('system',['inconsistent']),('prime',['wrong'])]:
  for op in ops:
   x=[r for r in rr if r['kind']==k and r['cohort']==op and r['peer_pass']]
   if x:q=min(x,key=order);selected[id(q)]=q
 # Largest peer-complete selected family case by expected work with manageable prior stream (<64MiB).
 for k in ['integer','fraction','system','polynomial','gcd','prime']:
  x=[r for r in rr if r['kind']==k and r['peer_pass'] and r['peer_bytes'] is not None and r['peer_bytes']<64*1024*1024 and r['price'][2]<=16000]
  if x:q=max(x,key=lambda r:(r['price'][0],id(r)));selected[id(q)]=q
 return selected
def reorder(rr):
 selected=selector(rr);priority=[];seen=set()
 def add(r):
  if id(r) not in seen:priority.append(r);seen.add(id(r))
 for r in sorted(selected.values(),key=lambda r:(r['price'][2],id(r))):add(r)
 # Explicit family frontier, increasing paid size, plus large primes first (small enough bound).
 for r in sorted([r for r in rr if r['category']=='curve' and r['kind'] in ('system','polynomial') or r['kind']=='prime' and r['cohort']=='frontier'],key=lambda r:(r['price'][2],id(r))):add(r)
 for r in rr:
  if r['category']=='curve' and r['kind'] in ('fraction','integer') and ('1536' in r['key'] or '2048' in r['key']):add(r)
 for r in rr:add(r)
 return priority
def log(r):
 return {k:r[k] for k in ('card','kind','key','observer','category','cohort','price','expected','sha256','peer_pass')}
def main():
 q=argparse.ArgumentParser();q.add_argument('--exe',type=pathlib.Path,required=True);q.add_argument('--arm',choices=['patched','peer'],required=True);a=q.parse_args()
 exe=a.exe.resolve();rr=plan();assert len(rr)==2604
 selected=selector(rr)
 if a.arm=='peer':
  # Predeclared diagnostic extension: smallest completed patched mismatch by distinct first field,
  # only where prior peer success; not rerunning known peer errors.
  p=lines(D,'PATCHED-RUNS-*.jsonl');ids={id(r):r for r in rr}
  by={}
  for v in p:
   if not v.get('matched') and v.get('outcome')=='return' and v.get('peer_pass'):
    k='value' if v.get('actual')!=v.get('expected') else 'price-or-events'
    if k not in by or v['expected_price'][2]<by[k]['expected_price'][2]:by[k]=v
  for v in by.values():selected[id(v)]=ids[id(v)]
  todo=sorted(selected.values(),key=lambda r:(r['price'][2],id(r)));budget=90
 else:todo=reorder(rr);budget=420
 done={id(r) for r in lines(D,a.arm.upper()+'-RUNS-*.jsonl')};todo=[r for r in todo if id(r) not in done]
 n=len(done);active=0
 while todo:
  beg=time.monotonic()
  with open(LOCK,'a+b') as lk:
   fcntl.flock(lk,fcntl.LOCK_EX);s=time.monotonic();count=0
   while todo and count<200 and (count==0 or time.monotonic()-s<5):
    r=todo.pop(0);count+=1
    if active+time.monotonic()-s>=budget:
     ans={**log(r),'arm':a.arm,'outcome':'NOT RUN-budget','matched':False}
    elif (r['price'][2]>100000 or r.get('bytes',0)>1048576) and not r['peer_pass']:
     ans={**log(r),'arm':a.arm,'outcome':'NOT RUN-frontier','matched':False}
    else:ans=evalrow(r,exe,a.arm,id(r) in selected)
    with (D/f'{a.arm.upper()}-RUNS-{n//50:03}.jsonl').open('a') as f:f.write(json.dumps(ans,ensure_ascii=False,separators=(',',':'))+'\n')
    n+=1
    if not ans['matched'] and not ans['outcome'].startswith('NOT RUN'):print('nonmatch',id(r),ans['outcome'],ans.get('exit'),ans.get('incomplete'),ans.get('actual'),ans.get('paid'),flush=True)
   active+=time.monotonic()-s
  print(a.arm,n,'pending',len(todo),'wait',round(s-beg,3),'active',round(active,3),flush=True)
 print('FINISHED',a.arm,n,'active',round(active,3),flush=True)
if __name__=='__main__':main()
