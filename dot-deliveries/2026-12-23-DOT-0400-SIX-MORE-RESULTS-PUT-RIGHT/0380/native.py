"""Baseline comparison of real patched scope/last records to independent model; serial slot, exact bounds."""
from model import *
import subprocess,tempfile,fcntl,resource
CAP=128*1024*1024;MEM=1<<30;TIME=4.8
BINS={'scope':'b93955bfd66d41213fc58de1297a654a3cf7a539df7c52a504367fa6d10223a1','last':'bec1a889ce33d5c31c277f859099708d44f716bdbbcbce2cfd3189ad43cf530c'}
def limits():resource.setrlimit(resource.RLIMIT_AS,(MEM,MEM));resource.setrlimit(resource.RLIMIT_FSIZE,(CAP,CAP))
def normcall(c):return c[:3]+c[4:]
def records(stream):
 trace=[];struct=[];calls=[];peak=None;out=None;W=C=0;E=0;bad=[];h=hashlib.sha256();total=0;pre=0;failed=[]
 for line in stream:
  h.update(line);total+=len(line)
  try:x=json.loads(line)
  except ValueError:bad.append('invalid JSON');continue
  k=x['kind']
  if k=='pre-entry':pre+=1;failed.append(x.get('report'));continue
  if k=='public-projection':assert out is None;peak=x.get('largest_alive');out=x['projection'];continue
  if k=='private-structure':
   t=x['transition'];n=x['definition'];s=x['occurrence'];aid=x['activation'];e=x['committed_prefix'];v=x.get('visit');sel=None
   if t=='analysis-select':a=x['selection'];sel=[a['kind'],a.get('position')]
   if t=='rule-selection':sel=[x['selection'],x['target'],x.get('callee_activation'),x.get('call_commit_ordinal'),x.get('selected',{}).get('rule')];v=None
   struct.append([t,n,s,aid,e,v,sel]);continue
  if k!='private-event':continue
  E0=x['committed_prefix_before'];E1=x['committed_prefix_after'];w,c=x['event_debit']
  if E0!=E:bad.append('prefix')
  if E1==E0:failed.append(dict(definition=x['definition'],occurrence=x['occurrence'],visit=x['visit'],phase=x.get('phase'),terminal=x.get('terminal'),requested=x.get('requested'),fragments=x['fragments']));continue
  if E1!=E0+1:bad.append('increment')
  E=E1;W+=w;C+=c
  if [W,C]!=x['committed_pair']:bad.append('pair')
  n,s,vi,aid=x['definition'],x['occurrence'],x['visit'],x['activation'];LC=None;formid=None;commit=next((a for a in x['fragments'] if a['phase']=='Commit'),None);assert commit is not None
  lc=next((a for a in x['fragments'] if a['phase']=='LiveCheck'),None)
  if lc:LC=[lc['values'],lc['rooms'],lc['growth']]
  if c:
   ref=commit['publication']['reference'];assert ref[0]=='formed';formid=ref[1]
  trace.append([n,s,vi,aid,w,c,LC,formid])
  if x['event']=='call':
   pay=x['fragments'][0]['prepayment'];args=[[a['reference'],a.get('paid_event',{}).get('commit_ordinal')] for a in pay];p=commit['publication'];target=x['source']['target'];assert [a['reference'] for a in p['bindings']]==[a[0] for a in args];calls.append([n,s,target,aid,p['activation'],E,args])
  if isinstance(x.get('terminal'),dict) and 'stop' in x['terminal']:failed.append(dict(definition=n,occurrence=s,visit=vi,phase=x.get('phase'),terminal=x['terminal']))
 return dict(trace=trace,struct=struct,calls=calls,peak=peak,projection=out,W=W,C=C,E=E,pre=pre,bad=bad,failed=failed,stdout_sha256=h.hexdigest(),stdout_bytes=total)
def compare(a,m):
 p=a['projection'] or {};out=m['terminal'];good=(not a['bad'] and not a['pre'] and [a[k] for k in ('W','C','E','peak')]==[m[k] for k in ('W','C','E','peak')] and p.get('result')==out.get('result') and a['trace']==m['trace'] and a['struct']==m['struct'] and a['calls']==[normcall(c) for c in m['calls']])
 if not good:
  details={k:([a.get(k),m.get(k)]) for k in ('W','C','E','peak') if a.get(k)!=m.get(k)};details.update(a_result=p,m_terminal=out,pre=a['pre'],bad=a['bad'])
  for k,x,y in (('trace',a['trace'],m['trace']),('struct',a['struct'],m['struct']),('calls',a['calls'],[normcall(c) for c in m['calls']])):
   j=next((i for i,(u,v) in enumerate(zip(x,y)) if u!=v),min(len(x),len(y)))
   if x!=y:details[k]=[j,x[j:j+1],y[j:j+1],len(x),len(y)]
  return False,details
 return True,{}
def observe(exe,d,m):
 raw=enc(d);t=time.monotonic();rc=None;fault=None
 with tempfile.TemporaryFile() as o,tempfile.TemporaryFile() as e:
  try:rc=subprocess.run([str(exe),d['batch']+'/'+d['start'],'ordinary','program-stdin',str(len(raw))],input=raw,stdout=o,stderr=e,timeout=TIME,preexec_fn=limits).returncode
  except subprocess.TimeoutExpired:fault='timeout'
  except OSError as x:fault='launch-'+type(x).__name__
  child=time.monotonic()-t;sz=o.tell();es=e.tell();o.seek(0);e.seek(0);err=e.read()
  if sz>=CAP or es>=CAP:fault='stream-cap'
  elif fault is None and rc is not None and rc<0:fault='signal-'+str(-rc)
  elif fault is None and rc==4:fault='storage-exhaustion'
  elif fault is None and (b'fatal error' in err.lower() or b'out of memory' in err.lower()):fault='fatal-abort'
  a={};detail={}
  if fault:
   x=hashlib.sha256()
   for line in o:x.update(line)
   a=dict(stdout_sha256=x.hexdigest(),stdout_bytes=sz);status='CAP'
  else:
   try:
    z=records(o);good,detail=compare(z,m);a={k:z[k] for k in ('stdout_sha256','stdout_bytes','peak','W','C','E','projection','pre','bad','failed')};a.update(trace_sha=sha(enc(z['trace'])),struct_sha=sha(enc(z['struct'])),calls_sha=sha(enc(z['calls'])));status='MATCH' if good and rc==0 and not err else 'DIFF'
   except (ValueError,KeyError,AssertionError,TypeError) as x:
    status='DIFF';detail=dict(parse=repr(x));o.seek(0);a=dict(stdout_sha256=sha(o.read()),stdout_bytes=sz)
  if status=='DIFF':
   o.seek(0);(P/'FIRST-DIFF.stdout').write_bytes(o.read());(P/'FIRST-DIFF.start.json').write_bytes(raw);(P/'FIRST-DIFF.stderr').write_bytes(err);(P/'FIRST-DIFF.model.json').write_bytes(enc(m))
  a.update(exit=rc,cap=fault,stderr_bytes=es,stderr_sha256=sha(err),stderr_head=err[:500].decode('utf8','replace'),status=status,detail=detail,child_s=round(child,6),capture_s=round(time.monotonic()-t,6),input_sha256=sha(raw));return a

def main():
 scope=Path(sys.argv[1]).resolve();last=Path(sys.argv[2]).resolve();lock=Path(sys.argv[3]).resolve();base={'scope':scope,'last':last};assert all(sha(base[k].read_bytes())==v for k,v in BINS.items())
 pred={r['key']:r for r in map(json.loads,(P/'PREDICTIONS.jsonl').read_text().splitlines())};draw=[r for r in map(json.loads,(P/'DRAW.jsonl').read_text().splitlines())];assert len(pred)==len(draw)==3000
 done={(r['key'],r['policy']) for r in map(json.loads,(P/'NATIVE-R0.jsonl').read_text().splitlines()) if r['status']=='MATCH'};plan=[(r,p) for r in draw for p in ('scope','last') if (r['key'],p) not in done];i=0;active=0.;groups=0
 with (P/'NATIVE.jsonl').open('x',buffering=1) as f:
  while i<len(plan):
   with lock.parent.parent.joinpath('queue-check.lock').open('ab') as desk,lock.open('ab') as l:
    fcntl.flock(desk,fcntl.LOCK_EX);fcntl.flock(l,fcntl.LOCK_EX);t=time.monotonic();count=0
    while i<len(plan) and count<100 and (not count or time.monotonic()-t<4.4):
     r,p=plan[i];d=r['doc'];q=pred[r['key']];assert sha(enc(d))==q['doc_sha256'];m=Model(d,p,'none').run();assert sha(enc(m['trace']))==q[p]['base']['trace_sha'] and sha(enc(m['struct']))==q[p]['base']['struct_sha'] and sha(enc(m['calls']))==q[p]['base']['calls_sha'];a=observe(base[p],d,m);a.update(key=r['key'],policy=p,cycle=r['cycle'],turns=r['turns']);f.write(enc(a).decode());i+=1;count+=1
     if a['status']!='MATCH':print(i,r['key'],p,a['status'],a['detail'],flush=True)
     if a['status']=='DIFF':return 1
    active+=time.monotonic()-t;groups+=1
   time.sleep(.02);print('progress',i,'/',len(plan),'groups',groups,'active',round(active,6),flush=True)
 print('complete',i,'groups',groups,'active',round(active,6),flush=True);return 0
if __name__=='__main__':raise SystemExit(main())
