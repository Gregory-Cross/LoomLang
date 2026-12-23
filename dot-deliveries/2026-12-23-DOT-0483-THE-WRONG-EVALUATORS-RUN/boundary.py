"""Supplementary page-derived boundary-specific semantic faults, independent of uncovered predicate no-ops.
Freeze the 8-slot boundary before running; this is a deliberately narrow representation edge, not a global mutant.
"""
import sys,pathlib,json,hashlib,subprocess,fcntl
q=pathlib.Path(sys.argv[1]).resolve();d=q/'delivery';b=q/'mutbuild';root=q.parent
base=(b/'program.ml').read_text()
changes=[
('let value = Core.value (string_of_int arity) in','let value = Core.value (string_of_int (if Fault.which=77 && arity=8 then 7 else arity)) in'),
('(Nat.add total (Nat.of_int (if Fault.which = 29 then j else j + 1)))','(Nat.add total (Nat.of_int (if Fault.which = 29 || (Fault.which=78 && j=8) then j else j + 1)))')]
for a,z in changes:
 assert base.count(a)==1
 base=base.replace(a,z)
import difflib
old=(b/'program.ml').read_text()
(d/'BOUNDARY.patch').write_text(''.join(difflib.unified_diff(old.splitlines(True),base.splitlines(True),fromfile='mutation/program.ml',tofile='boundary/program.ml')))
(d/'BOUNDARY-FREEZE.md').write_text('77: length of an 8-slot tuple reports 7 (off-by-one at a binary width boundary). 78: form an 8-slot tuple but omit header work at that boundary. Both actual semantic rules; original 70 unchanged. For each use a repeated payload and 8 positions; page length quote (5,4) and tuple quote (25,9) at natural width2, entry/read totals respectively 2 and 9. Frozen before any boundary run.\n')
# tuple price s+j+1=16+8+1=25; total 34,9. length total7,4.
(b/'program.ml').write_text(base)
lock=open(root/'loom-workshop-r5/build.lock','a');opt=root/'loom-workshop-r5/prefix/bin/ocamlopt'
import os
env={**os.environ,'PATH':str(opt.parent)+':'+os.environ['PATH']}
fcntl.flock(lock,fcntl.LOCK_EX)
try:
 for m in ['program','admission','driver']:subprocess.run([str(opt),'-open','Compat','-c',m+'.ml'],cwd=b,env=env,check=True,timeout=60)
finally:fcntl.flock(lock,fcntl.LOCK_UN)
# execute same sealed full panels for two added source variants.
raw=(d/'run.py').read_text().replace('for n in range(71):','for n in range(77,79):').replace("donepath=d/'TESTS.jsonl'","donepath=d/'BOUNDARY-RESULTS.jsonl'")
raw=raw.replace(" row['seconds']=time.monotonic()-began", """ if 'image_sha256' in row:
  name='length-eight' if n==77 else 'tuple-eight'
  witness=next(json.loads(x) for x in (d/'second/expected.jsonl').read_text().splitlines() if json.loads(x)['name']==name)
  raw=(d/'second/documents'/f'{name}.json').read_bytes()[:-1]
  wrows=[]
  for observer in suite.OBSERVERS:
   answer=suite.ask_evaluator(str(b/'mutant'),raw,observer)
   code,stdout,message=answer
   rec={'observer':observer,'exit':code,'bytes':len(stdout),'sha256':sha(stdout),'baseline_sha256':witness['answers'][observer]['sha256']}
   if code==0:
    try:
     rr=[json.loads(l) for l in stdout.decode().split('\\n') if l]
     rec['result']=rr[-1]['projection']['result']
     settled=next(z for z in reversed(rr) if z.get('kind')=='private-event')['settled']
     rec['paid']=[1000-settled[0],1000-settled[1]]
    except (KeyError,StopIteration,ValueError):rec['result']='noncomplete'
   wrows.append(rec)
  row['witness']=wrows
 row['seconds']=time.monotonic()-began""")
exec(compile(raw,'boundary-run','exec'))
