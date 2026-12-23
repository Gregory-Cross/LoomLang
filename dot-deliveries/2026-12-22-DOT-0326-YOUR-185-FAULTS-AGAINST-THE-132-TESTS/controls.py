"""Benign isolated harness controls only. No actual evaluator/compiler executable."""
from pathlib import Path
import argparse, gzip, json, hashlib, shutil, subprocess, sys, tempfile, os
A=argparse.ArgumentParser();A.add_argument('suite',type=Path);A.add_argument('original',type=Path);args=A.parse_args();S=args.suite.resolve();O=args.original.resolve()
rows=list(map(json.loads,(S/'set/EXPECTED.jsonl').open()));by={r['name']:r for r in rows};names=list(by)
suc='names-of-a-length-the-document-has';ref='five-grounds-in-declarations';rec={}
for l in gzip.open(S/'set/records-today.jsonl.gz','rt'):
 n,o,t=json.loads(l)
 if n in (suc,ref):rec[n,o]=t
cases=[('positive',suc,'evaluator','exact'),('empty-manifest',None,'evaluator','empty'),('missing-file',suc,'evaluator','missing'),('empty-success',suc,'evaluator','nodata'),('both-wrong-exits',suc,'evaluator','exit2'),('nonvoid-refusal',ref,'evaluator','nonvoid'),('compiled-no-count',ref,'compiled','no-count'),('all-wait',suc,'compiled','wait'),('shortened-full-set',None,'evaluator','short'),('duplicate-name',None,'evaluator','duplicate-name'),('duplicate-doc-bytes',None,'evaluator','duplicate-doc'),('old-doc-under-new-name',suc,'evaluator','old-name'),('self-consistent-reseal',None,'evaluator','reseal'),('duplicate-request',suc,'evaluator','repeated-request'),('missing-observer',suc,'compiled','missing-observer'),('unexpected-exit',suc,'evaluator','exit9'),('wrong-ending',suc,'evaluator','wrong-ending')]
def setup(root,patched,mode,n):
 for name in ('set','rules','tools'):
  shutil.copytree(S/name,root/name)
 (root/'more').mkdir();(root/'more/EXPECTED.jsonl').write_bytes(b'')
 with gzip.open(root/'more/records-today.jsonl.gz','wt'):pass
 run=S/'run_set.py' if patched else O/'orig-run_set.py';obs=S/'tools/observe.py' if patched else O/'orig-observe.py'
 shutil.copyfile(run,root/'run_set.py');shutil.copyfile(obs,root/'tools/observe.py')
 if mode in ('empty','short','duplicate-name','duplicate-doc','reseal'):
  rr=[dict(r) for r in rows]
  if mode=='empty':rr=[]
  if mode=='short':rr=[by[suc]]
  if mode=='duplicate-name':rr[1]=rr[0]
  if mode=='duplicate-doc':rr[1]['document_sha256']=rr[0]['document_sha256']
  if mode=='reseal':rr[1]['source']='changed manifest metadata'
  (root/'set/EXPECTED.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rr))
  if mode=='short':
   for p in (root/'set').glob('*.json'):
    if p.stem!=suc:p.unlink()
   with gzip.open(root/'set/records-today.jsonl.gz','wt') as f:
    for o in ('ordinary','linked-exact'):f.write(json.dumps((suc,o,rec[suc,o]))+'\n')
 if mode=='missing':(root/'set'/(suc+'.json')).unlink()
 if mode=='old-name':shutil.copyfile(root/'set'/(names[0]+'.json'),root/'set'/(suc+'.json'))
 # Stub exactly selected, no OS child called. Imported observe.short is original or repaired parser.
 body={'exact':"return (0, STREAMS[o], '')",'nodata':"return (0,b'', '')",'exit2':"return (2,b'', 'document error')",'nonvoid':"return (2,b'{\\\"kind\\\":\\\"private-event\\\"}\\n','document has 5 pre-entry faults')",'exit9':"return (9,b'', 'other exit')",'wrong-ending':"return (2,b'', 'document error')"}.get(mode,"return (0, STREAMS[o], '')")
 with (root/'tools/observe.py').open('a') as f:
  f.write('\nSTREAMS='+repr({o:rec[suc,o].encode() for o in ('ordinary','linked-exact')})+'\n')
  f.write('def evaluator(program,raw,o,timeout=20):\n    '+body+'\n')
 # compiled constructor is simulated; no C or native compilation.
 expr={'no-count':"{o:(2,b'', 'generic reader error without count') for o in observers}",'wait':'"waits: rules"','missing-observer':"{observers[0]:(0,STREAMS[observers[0]],'')}"}.get(mode,'"waits: rules"')
 (root/'tools/compiled.py').write_text('from observe import STREAMS\nclass Compiled:\n def __init__(self,*args):pass\n def answers(self,n,raw,observers):\n  return '+expr+'\n')
def run():
 out=[]
 with tempfile.TemporaryDirectory() as td:
  for label,n,kind,mode in cases:
   for patched in (False,True):
    # Original full suite with arbitrary stub success would be very noisy; run only relevant historical false-pass controls and named controls.
    if not patched and mode in ('empty','duplicate-name','duplicate-doc','reseal','old-name','repeated-request','missing-observer','exit9','wrong-ending'):continue
    root=Path(td)/(label+('-new' if patched else '-old'));root.mkdir();setup(root,patched,mode,n)
    argv=[sys.executable,'-B','-c','import os,sys,runpy;os.cpu_count=lambda:1;sys.argv=["run_set.py"]+sys.argv[1:];runpy.run_path("run_set.py",run_name="__main__")',kind,'stub-only']
    if n:argv += [n,n] if mode=='repeated-request' else [n]
    p=subprocess.run(argv,cwd=root,capture_output=True,text=True,timeout=20)
    sout=p.stdout.replace(td,'<fixture>').replace(sys.executable,'<python>');serr=p.stderr.replace(td,'<fixture>').replace(sys.executable,'<python>')
    result={'control':label,'runner':'repaired' if patched else 'original','exit':p.returncode,'stdout':sout,'stderr_final':serr.splitlines()[-1] if serr else ''};out.append(result)
    if patched:assert (p.returncode==0)==(label=='positive'),result
 print(json.dumps(out,ensure_ascii=False,indent=2))
if __name__=='__main__':run()
