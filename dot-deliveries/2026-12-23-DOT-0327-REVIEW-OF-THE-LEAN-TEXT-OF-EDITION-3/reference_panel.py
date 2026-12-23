"""Unchanged OCaml evaluator only, not Lean agreement. Exact benign panel, bounded serial children."""
from pathlib import Path
import hashlib,json,fcntl,subprocess,tempfile,resource,time,collections,sys
Q=Path(sys.argv[1]).resolve();W=Q/'work';EXE=Q.parent/'workshop-base/build/evaluator';LOCK=Q.parent/'loom-workshop-r5/build.lock';SHA=lambda b:hashlib.sha256(b).hexdigest();assert SHA(EXE.read_bytes())=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad';CAP=2_000_000;OBS=('ordinary','linked-exact');ACTIVE=120

def limit():
 resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_FSIZE,(CAP+1,CAP+1));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
def run(b,doc,observer):
 tic=time.monotonic();r={'exit':None,'incomplete':None}
 with tempfile.TemporaryFile() as o,tempfile.TemporaryFile() as e:
  try:p=subprocess.run([str(EXE),doc['batch']+'/'+doc['start'],observer,'program-stdin',str(len(b))],input=b,stdout=o,stderr=e,timeout=4,preexec_fn=limit);r['exit']=p.returncode
  except subprocess.TimeoutExpired:r['incomplete']='timeout'
  if o.tell()>CAP or e.tell()>CAP:r['incomplete']='stream-cap'
  if r['exit'] is not None and r['exit']<0:r['incomplete']=r['incomplete'] or 'signal'
  o.seek(0);e.seek(0);out=o.read();err=e.read()
 r.update(stdout_sha=SHA(out),stdout_bytes=len(out),stderr_sha=SHA(err),stderr_bytes=len(err),wall_s=round(time.monotonic()-tic,6));return r,out,err

def parse(r,out,err,doc,observer):
 if r['incomplete']:return {'ending':'incomplete'}
 if r['exit']==2 and not out:
  import re
  m=re.search(rb'has (\d+) pre-entry faults',err);return {'ending':'refused','grounds':int(m[1]) if m else None}
 if r['exit'] or not out or not out.endswith(b'\n'):return {'ending':'invalid'}
 try:
  rows=[json.loads(z) for z in out.split(b'\n')[:-1]];assert len(rows)>0
  if rows[-1]['kind']=='pre-entry':assert len(rows)==1;return {'ending':'report','cause':rows[-1]['report']['cause']}
  assert rows[-1]['kind']=='public-projection' and all(x['kind']!='public-projection' for x in rows[:-1]);p=rows[-1]['projection'];ee=[x for x in rows if x['kind']=='private-event'];paid=[0,0];commits=0;selected=None;site_events=[];laststop=None
  for x in ee:
   delta=x['event_debit']
   for j in range(2):paid[j]+=delta[j]
   if 'commit' in x['terminal']:
    commits+=1;site_events.append([x['definition'],x['occurrence'],x['visit']]);
    if site_events[-1]==doc['selection']:selected=[delta,x['settled']]
   assert x['committed_pair']==paid and x['committed_prefix_after']==commits
   if 'stop' in x['terminal']:laststop=x['terminal']['stop']
  if 'result' in p:ending='return';value=p['result']
  elif 'failure' in p:ending='failure';value=p['failure']
  elif 'stop' in p:
   ending='cut '+p['stop']['axis'] if 'axis' in p['stop'] else 'stop '+laststop['after'];value=None
  else:raise ValueError('unknown terminal')
  linked=[p['selected_debit'],p['available']] if observer=='linked-exact' else None
  if linked is not None:assert linked==(selected or [[0,0],ee[-1]['settled']])
  return {'ending':ending,'result':value,'paid':paid,'commits':commits,'visited_paid':site_events,'linked':linked,'records':len(rows)}
 except (AssertionError,KeyError,ValueError,TypeError,IndexError) as e:return {'ending':'invalid','error':repr(e)[:300]}

def main():
 raw=(W/'starts.jsonl').read_bytes().split(b'\n')[:-1];meta=list(map(json.loads,(W/'starts-meta.jsonl').open()));assert len(raw)==len(meta)==2000;active=0.;h=LOCK.open('a');f=(W/'reference-results.jsonl').open('w');firsts=collections.Counter()
 # Hold slot in short batches, release between; all direct children serial.
 i=0
 while i<len(raw) and active<ACTIVE:
  fcntl.flock(h,fcntl.LOCK_EX);tic=time.monotonic()
  try:
   while i<len(raw) and time.monotonic()-tic<4.5 and active+time.monotonic()-tic<ACTIVE:
    b=raw[i];m=meta[i];assert SHA(b)==m['sha256'];doc=json.loads(b);assert doc['start']==m['id'];prev=None
    for o in OBS:
     r,out,err=run(b,doc,o);v=parse(r,out,err,doc,o);prediction=m['prediction'];match=None
     if prediction:match=(v.get('ending')==prediction['kind'] and v.get('result')==prediction['result'] and v.get('paid')==prediction['paid'])
     if o=='ordinary':prev=v;obsagree=None
     else:obsagree=(all(prev.get(k)==v.get(k) for k in ('ending','result','paid','commits','visited_paid')) if prev.get('ending') not in ('incomplete','invalid','report','refused') and v.get('ending') not in ('incomplete','invalid','report','refused') else None)
     row={'id':m['id'],'family':m['family'],'observer':o,'doc_sha':m['sha256'],'predicted_arithmetic_match':match,'cross_observer_match':obsagree,**r,**v};f.write(json.dumps(row,ensure_ascii=False,separators=(',',':'))+'\n');f.flush();firsts[v['ending']]+=1
     # Keep only first small raw capture of each ending and any bad prediction; deterministic bank itself reconstructible.
     if firsts[v['ending']]==1 or match is False or obsagree is False:
      d=W/'examples';d.mkdir(exist_ok=True);(d/(m['id']+'-'+o+'.jsonl')).write_bytes(out)
    i+=1
   print('docs',i,'active',round(active+time.monotonic()-tic,3),flush=True)
  finally:active+=time.monotonic()-tic;fcntl.flock(h,fcntl.LOCK_UN)
 print('complete documents',i,'offered',2*i,'active',round(active,3),'endings',dict(firsts),flush=True)
if __name__=='__main__':main()
