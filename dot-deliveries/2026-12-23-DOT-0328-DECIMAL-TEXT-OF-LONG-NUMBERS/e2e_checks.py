"""End-to-end patch parity, ordinary and linked-exact, independent result verification."""
import fcntl,hashlib,json,sys,time
from run_micro import WORK,LOCK,capture
from suite_checks import executable
sys.set_int_max_str_digits(0)
out=WORK/'e2e.jsonl'
docs=json.loads((WORK/'../delivery/E2E_INPUTS.json').read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
with out.open('x',buffering=1) as f:
 for row in docs:
  op,w=row['op'],row['width']; raw=(WORK/'e2e-inputs'/row['file']).read_bytes()
  assert sha(raw)==row['sha256']
  expect=1<< (w if op=='add' else w-1)
  for mode in (['base','patch1'] if op=='add' else ['patch1']):
   for observer,reps in [('ordinary',3),('linked-exact',1)]:
    for rep in range(reps):
     records={}; outputs={}
     for method in (['original','horner'] if rep%2==0 else ['horner','original']):
      if (WORK/'STOP_AFTER_GROUP').exists():raise SystemExit('checkpoint')
      exe=executable(mode,'regular',method)
      with LOCK.open('ab') as l:
       fcntl.flock(l,fcntl.LOCK_EX)
       status,b,e=capture([str(exe),f'Dot0328/{op}-{w}',observer,'program-stdin',str(len(raw))],raw,timeout=4.8)
      time.sleep(.016)
      complete=status['exit']==0 and status['capped'] is None and not e
      proj=None; correct=None; classification='incomplete'
      if complete:
       try:
        rs=[json.loads(line) for line in b.splitlines()]
        projections=[r for r in rs if r['kind']=='public-projection']
        if len(projections)==1:
         proj=projections[0].get('projection')
         if proj is None:
          proj=projections[0]
         val=proj.get('result')
         classification='return' if val is not None else 'nonreturn'
         correct=val==expect if isinstance(val,int) else (val==str(expect) if isinstance(val,str) else None)
        else:classification='preentry_or_missing_projection'
       except (ValueError,TypeError,KeyError) as ex:classification='parse_error'
      records[method]={**status,'complete':complete,'stdout_bytes':len(b),'stdout_sha256':sha(b),'stderr_bytes':len(e),'stderr_sha256':sha(e),'classification':classification,'independent_result_equal':correct,'stderr_note':e[:300].decode(errors='replace')}
      outputs[method]=(b,e)
     pair=all(records[a]['complete'] for a in records) and outputs['original']==outputs['horner']
     f.write(json.dumps(dict(op=op,width=w,mode=mode,observer=observer,rep=rep,doc_sha256=sha(raw),arms=records,exact_pair=pair),separators=(',',':'))+'\n')
