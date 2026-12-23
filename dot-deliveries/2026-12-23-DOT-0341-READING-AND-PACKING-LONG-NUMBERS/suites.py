"""Exact actual suite replay, baseline raw byte comparison, per-image captures compressed in scratch."""
from run_common import *
import importlib.util,gzip
from collections import Counter
def module(path):
 spec=importlib.util.spec_from_file_location('bound_run',path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
run=module(WORK/'reference/ocaml/run.py')
def plans():
 for suite,(gen,expected) in run.SUITES.items():
  fixtures={}; p=[(key,obs,args) for key,allowed,*args in gen(fixtures) for obs in allowed]
  assert len(p)==expected and len({(k,o) for k,o,a in p})==expected
  yield suite,p
CAPS=WORK/'suite-raw';CAPS.mkdir(exist_ok=True)
def fpath(tag,prof,suite,i,stream):return CAPS/f'{tag}-{prof}-{suite}-{i:04}-{stream}.gz'
def load(tag,prof,suite,i,stream):return gzip.decompress(fpath(tag,prof,suite,i,stream).read_bytes())
def save(tag,prof,suite,i,stream,b):
 path=fpath(tag,prof,suite,i,stream);path.write_bytes(gzip.compress(b,compresslevel=1,mtime=0))
def diff(a,b):
 if a==b:return None
 # Find first differing line, not fabricated equivalence.
 aa=a.splitlines();bb=b.splitlines();idx=next((i for i,(x,y) in enumerate(zip(aa,bb)) if x!=y),min(len(aa),len(bb)))
 x=aa[idx] if idx<len(aa) else b'';y=bb[idx] if idx<len(bb) else b''
 return dict(line=idx,baseline_sha256=sha(x),actual_sha256=sha(y),baseline_prefix=x[:220].decode(errors='replace'),actual_prefix=y[:220].decode(errors='replace'))
def main(tags):
 log=WORK/'suite-runs.jsonl';done={(x['tag'],x['profile'],x['suite'],x['index']) for x in map(json.loads,log.read_text().splitlines())} if log.exists() else set()
 plan=[]
 for suite,rows in plans():
  for i,(name,obs,args) in enumerate(rows):
   for prof in ('regular','probe'):
    for tag in tags:
     if (tag,prof,suite,i) not in done:plan.append((tag,prof,suite,i,name,obs,args))
 with log.open('a',buffering=1) as f:
  for tag,prof,suite,i,name,obs,args in groups(plan):
   exe=WORK/f'{tag}-{prof}/evaluator';assert exe.is_file()
   input_data=None;argv=list(args)
   if len(args)==2 and args[0]=='program' and len(args[1])>=120000:
    input_data=bytes.fromhex(args[1]);argv=['program-stdin',str(len(input_data))]
   status,b,e=capture([str(exe),name,obs,*argv],input_data)
   save(tag,prof,suite,i,'stdout',b);save(tag,prof,suite,i,'stderr',e)
   complete=status['exit']==0 and not status['capped'] and (prof=='probe' or not e)
   kinds={}
   if complete:
    try:kinds=dict(Counter(json.loads(ln)['kind'] for ln in b.splitlines()))
    except (ValueError,TypeError,KeyError):complete=False
   oldb=load('W',prof,suite,i,'stdout') if tag!='W' else b
   olde=load('W',prof,suite,i,'stderr') if tag!='W' else e
   row=dict(tag=tag,profile=prof,suite=suite,index=i,name=name,observer=obs,argv_sha256=sha(json.dumps(args,separators=(',',':')).encode()),**status,
    complete=complete,stdout_bytes=len(b),stdout_sha256=sha(b),stderr_bytes=len(e),stderr_sha256=sha(e),kinds=kinds,
    stdout_equal=complete and b==oldb,stderr_equal=complete and e==olde,diagnostic_diff=diff(olde,e) if complete else None,canonical_diff=diff(oldb,b) if complete else None)
   f.write(json.dumps(row,separators=(',',':'),ensure_ascii=False)+'\n')
def summarize(tags):
 rows=list(map(json.loads,(WORK/'suite-runs.jsonl').read_text().splitlines()))
 g={(r['tag'],r['profile'],r['suite'],r['index']):r for r in rows};assert len(g)==len(rows)
 ret=[]
 for suite,p in plans():
  for tag in tags:
   for prof in ('regular','probe'):
    rr=[g[tag,prof,suite,i] for i in range(len(p)) if (tag,prof,suite,i) in g]
    hs,hd=hashlib.sha256(),hashlib.sha256();sb=sd=0
    for r in rr:
     b=load(tag,prof,suite,r['index'],'stdout');e=load(tag,prof,suite,r['index'],'stderr')
     assert sha(b)==r['stdout_sha256'] and sha(e)==r['stderr_sha256']
     hs.update(b);hd.update(e);sb+=len(b);sd+=len(e)
    bound=run.REFERENCE_RECORDS[suite][None]
    db=run.REFERENCE_DIAGNOSTICS['regular'][None] if prof=='regular' else (run.REFERENCE_DIAGNOSTICS['probe'][None] if suite=='baseline' else run.PROGRAM_DIAGNOSTICS[suite])
    ret.append(dict(tag=tag,profile=prof,suite=suite,runs=len(rr),planned=len(p),complete=sum(x['complete'] for x in rr),stdout_equal=sum(x['stdout_equal'] for x in rr),stderr_equal=sum(x['stderr_equal'] for x in rr),
      stdout_bytes=sb,stdout_sha256=hs.hexdigest(),stderr_bytes=sd,stderr_sha256=hd.hexdigest(),original_bound_canonical=(len(rr)==len(p) and all(x['complete'] for x in rr) and (sb,hs.hexdigest())==bound),
      original_bound_diagnostic=(len(rr)==len(p) and all(x['complete'] for x in rr) and (sd,hd.hexdigest())==db)))
 (WORK/'suite-summary.json').write_text(json.dumps(ret,indent=2)+'\n')
 print('suite rows',len(rows),'canonical exact',sum(r['stdout_equal'] for r in rows),'diagnostics exact',sum(r['stderr_equal'] for r in rows))
if __name__=='__main__':
 if sys.argv[1]=='summary':summarize(sys.argv[2:])
 else:main(sys.argv[1:])
