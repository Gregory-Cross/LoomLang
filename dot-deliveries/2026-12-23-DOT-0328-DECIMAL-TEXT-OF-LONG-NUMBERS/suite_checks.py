"""Replay 13 exact public run.py plans. Byte compare each raw regular/probe image capture, not just hashes."""
import hashlib,importlib.util,json,fcntl,time,sys
from pathlib import Path
from collections import Counter
from run_micro import WORK,LOCK,capture
ROOT=WORK.parents[1]
def module(path):
 spec=importlib.util.spec_from_file_location('bound_run',path)
 m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def digest(b):return hashlib.sha256(b).hexdigest()
run=module(WORK/'reference/ocaml/run.py')
def executable(mode,profile,method):
 if (mode,profile,method)==('base','regular','original'):
  return (ROOT/'workshop-base/build/evaluator').resolve()
 return (WORK/f'{mode}-{profile}-{method}/evaluator').resolve()
images={(mode,profile,method):executable(mode,profile,method) for mode in ['base','patch1'] for profile in ['regular','probe'] for method in ['original','horner']}
def plans():
 for suite,(gen,expected_runs) in run.SUITES.items():
  fixtures={}; p=[(key,observer,args) for key,allowed,*args in gen(fixtures) for observer in allowed]
  assert len(p)==expected_runs and len({(k,o) for k,o,args in p})==expected_runs
  yield suite,p
def main():
 assert all(p.is_file() for p in images.values()),[str(p) for p in images.values() if not p.is_file()]
 assert digest(images['base','regular','original'].read_bytes())=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
 all_summaries=[]
 log=WORK/'suites.jsonl'
 # one run, starts in generator order. Every suite aggregate hashes include all captured bytes (caps flagged).
 with log.open('x',buffering=1) as f:
  for suite,plan in plans():
   stats={t:{'complete':0,'canonical_bytes':0,'diagnostic_bytes':0,'canonical_hash':hashlib.sha256(),'diagnostic_hash':hashlib.sha256(),'nonzero':0,'capped':0,'ordinary_stderr':0} for t in images}
   checks=Counter()
   last=None; started=time.monotonic()
   # Periodically acquire shared native slot for short groups.
   with LOCK.open('ab') as lock:
    locked=False; deadline=0
    try:
     for n,(name,observer,args) in enumerate(plan):
      pending={}; data=None; argv=list(args)
      if len(args)==2 and args[0]=='program' and len(args[1])>=120000:
       data=bytes.fromhex(args[1]);argv=['program-stdin',str(len(data))]
      row={'suite':suite,'index':n,'name':name,'observer':observer,'arguments_sha256':digest(json.dumps(args,separators=(',',':')).encode()),'adapter':data is not None,'arms':{},'pairs':{}}
      for tag,exe in images.items():
       if not locked or time.monotonic()>=deadline:
        if locked:fcntl.flock(lock,fcntl.LOCK_UN);time.sleep(.016)
        locked=False
        if (WORK/'STOP_AFTER_GROUP').exists():raise SystemExit("checkpoint requested")
        fcntl.flock(lock,fcntl.LOCK_EX);locked=True;deadline=time.monotonic()+4.3
       status,body,diag=capture([str(exe),name,observer,*argv],data,timeout=4.8)
       state=stats[tag]
       complete=status['exit']==0 and status['capped'] is None
       if tag[1]=='regular' and diag:complete=False;state['ordinary_stderr']+=1
       if complete:
        try: kinds=Counter(json.loads(line)['kind'] for line in body.splitlines())
        except (ValueError,TypeError,KeyError):complete=False;kinds={}
       else:kinds={}
       state['complete']+=complete;state['nonzero']+=status['exit']!=0;state['capped']+=status['capped'] is not None
       state['canonical_bytes']+=len(body);state['canonical_hash'].update(body)
       state['diagnostic_bytes']+=len(diag);state['diagnostic_hash'].update(diag)
       row['arms']['/'.join(tag)]={**status,'complete':complete,'canonical_bytes':len(body),'canonical_sha256':digest(body),'diagnostic_bytes':len(diag),'diagnostic_sha256':digest(diag),'kinds':dict(kinds)}
       pending[tag]=(body,diag,status,complete)
      for mode in ['base','patch1']:
       for profile in ['regular','probe']:
        a,b=pending[mode,profile,'original'],pending[mode,profile,'horner']
        pair=(a[3] and b[3] and a[0]==b[0] and a[1]==b[1])
        row['pairs'][f'{mode}/{profile}']={'equal':pair,'both_complete':a[3] and b[3],'same_exit':a[2]['exit']==b[2]['exit'],'same_stdout_bytes':a[0]==b[0],'same_stderr_bytes':a[1]==b[1]}
        checks[f'{mode}/{profile}/equal']+=pair
        checks[f'{mode}/{profile}/both_complete']+=a[3] and b[3]
      f.write(json.dumps(row,separators=(',',':'))+'\n')
    finally:
     if locked:fcntl.flock(lock,fcntl.LOCK_UN)
   summary={'suite':suite,'runs':len(plan),'pairs':dict(checks),'arms':{},'wall_s':time.monotonic()-started}
   for tag,state in stats.items():
    result={k:v for k,v in state.items() if k not in ('canonical_hash','diagnostic_hash')}
    result['canonical_sha256']=state['canonical_hash'].hexdigest();result['diagnostic_sha256']=state['diagnostic_hash'].hexdigest()
    result['match_bound_records']=(state['complete']==len(plan) and (result['canonical_bytes'],result['canonical_sha256'])==run.REFERENCE_RECORDS[suite][None])
    diag_expect=run.REFERENCE_DIAGNOSTICS['regular'][None] if tag[1]=='regular' else (run.REFERENCE_DIAGNOSTICS['probe'][None] if suite=='baseline' else run.PROGRAM_DIAGNOSTICS[suite])
    result['match_bound_diagnostic']=(state['complete']==len(plan) and (result['diagnostic_bytes'],result['diagnostic_sha256'])==diag_expect)
    summary['arms']['/'.join(tag)]=result
   all_summaries.append(summary)
   (WORK/'suite-summary.json').write_text(json.dumps(all_summaries,indent=2)+'\n')
   print(suite,len(plan),dict(checks),flush=True)
if __name__=='__main__':main()
