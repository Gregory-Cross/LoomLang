import argparse,hashlib,json,subprocess,tempfile,resource,fcntl,time,pathlib,sys
from draw import panel
from marked_model import Marked
from model_scope import Model
from model_last import Last
from notation import canonical
CAP=8000001
def sha(b):return hashlib.sha256(b).hexdigest()
def limit():
 resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_FSIZE,(CAP,CAP))
def render(v):
 if isinstance(v,int):return v
 def inner(v):
  if isinstance(v,int):return str(v)
  if len(v)==4 and v[0]=='case':return f'{v[1]}.{v[2]}({inner(v[3])})'
  return '⟨'+','.join(map(inner,v))+'⟩'
 return inner(v)
def project(m):
 return [(e['site'],e['row'],e['quote'],[x for x in e['fragments'] if isinstance(x,dict) and x.get('phase')=='LiveCheck'],e['outcome']) for e in m['events']]
def native(exe,d,m):
 b=canonical(d);start=time.monotonic()
 with tempfile.TemporaryFile() as f,tempfile.TemporaryFile() as err:
  try:exit=subprocess.run([str(exe),d['batch']+'/'+d['start'],'ordinary','program-stdin',str(len(b))],input=b,stdout=f,stderr=err,preexec_fn=limit,timeout=5).returncode
  except subprocess.TimeoutExpired:exit=None
  f.seek(0);raw=f.read(CAP);err.seek(0);diag=err.read(CAP)
 r={'exit':exit,'bytes':len(raw),'sha256':sha(raw),'start_sha256':sha(b),'stderr':diag.decode(errors='replace'),'seconds':round(time.monotonic()-start,5)}
 if exit is None or len(raw)>=CAP or len(diag)>=CAP or exit or diag:
  r['status']='timeout' if exit is None else 'stream-cap' if len(raw)>=CAP or len(diag)>=CAP else 'abnormal';return r
 try:
  allrows=[json.loads(l) for l in raw.splitlines()];es=[x for x in allrows if x.get('kind')=='private-event'];p=[x for x in allrows if x.get('kind')=='public-projection'];assert len(p)==1
  actual=[([e['definition'],e['occurrence'],e['visit']],e['event'],e['requested'],[x for x in e['fragments'] if x.get('phase')=='LiveCheck'],'paid' if any(x['phase']=='Commit' for x in e['fragments']) else 'not-paid') for e in es]
  expected=project(m)
  # A jump is still the call row in wire event names; inspect publication separately.
  expected=[(s,'call' if row=='jump' else row,q,checks,o) for s,row,q,checks,o in expected]
  r.update(peak=p[0]['largest_alive'],paid=[sum(e['event_debit'][i] for e in es) for i in (0,1)],result=p[0]['projection'].get('result'),events=len(es),jumps=sum(e['event']=='call' and not any(f['phase']=='LiveCheck' for f in e['fragments']) for e in es),waiting=sum(e['event']=='call' and any(f['phase']=='LiveCheck' for f in e['fragments']) for e in es))
  r['status']='match' if len(actual)==len(expected) and actual==expected and r['paid']==m['paid'] and r['peak']==m['peak'] and r['result']==render(m['value']) else 'difference'
  if r['status']=='difference':
   r['first']=next(([i,a,e] for i,(a,e) in enumerate(zip(actual,expected)) if a!=e),None)
 except (AssertionError,TypeError,ValueError,KeyError) as e:r.update(status='parse-error',reason=str(e))
 return r
def main():
 a=argparse.ArgumentParser();a.add_argument('--scope',type=pathlib.Path);a.add_argument('--last',type=pathlib.Path);a.add_argument('--lock',type=pathlib.Path);a.add_argument('--first',type=int,default=0);a.add_argument('--end',type=int,default=3000);a.add_argument('--peaks',type=pathlib.Path);o=a.parse_args()
 resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
 if o.scope:
  assert sha(o.scope.read_bytes())=='b93955bfd66d41213fc58de1297a654a3cf7a539df7c52a504367fa6d10223a1'
  assert sha(o.last.read_bytes())=='bec1a889ce33d5c31c277f859099708d44f716bdbbcbce2cfd3189ad43cf530c'
 for i,f,d in panel():
  if not o.first<=i<o.end:continue
  s=Marked(d,False);r=Marked(d,True);sm=s.run();rm=r.run();old=Model(d).run()
  try:prev=Last(d).run();old_last=project(prev)==project(rm) and prev['peak']==rm['peak']
  except Exception as e:old_last='exception:'+type(e).__name__
  row={'id':i,'family':f,'scope':sm['peak'],'last':rm['peak'],'value':sm['value'],'paid':sm['paid'],'events':len(sm['events']),'jumps':r.jumps,'waiting':r.waits,'activations':r.iterations,'scope_0356':project(sm)==project(old) and old['peak']==sm['peak'],'last_0356':old_last,'same_result':sm['value']==rm['value'] and sm['paid']==rm['paid'] and sm['outcome']==rm['outcome'],'dominates':all(b['V']<=a['V'] for a,b in zip(sm['events'],rm['events']))}
  if o.scope:
   with o.lock.open('rb') as lock:
    fcntl.flock(lock,fcntl.LOCK_EX)
    row['native_scope']=native(o.scope.resolve(),d,sm);row['native_last']=native(o.last.resolve(),d,rm)
  if o.peaks and i<12:
   row['peak_scope']=s.peaks[-1] if s.peaks else None;row['peak_last']=r.peaks[-1] if r.peaks else None
  print(json.dumps(row,separators=(',',':'),ensure_ascii=False),flush=True)
if __name__=='__main__':main()
