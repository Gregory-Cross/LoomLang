import collections,importlib.util,json,pathlib,runpy,subprocess,tempfile,sys
from page_checker import inspect
P=pathlib.Path
root=P(sys.argv[1]).resolve()
draft=root/'inputs/cloud-deliveries/2026-12-23-run-sheet/tool/run_sheet.py'
old=root/'inputs/dot-deliveries/2026-12-23-DOT-0540-THE-RUN-SHEET-MADE-ANEW/run_sheet.py'
def load(n,p):
 spec=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
r=load('new',draft);o=load('old',old)
ref=runpy.run_path(str(root/'inputs/reference/ocaml/run.py'))
jobs={}
for s,(gen,_) in ref['SUITES'].items():
 for name,ob,*args in gen({}):
  if args[0]=='program':
   raw=bytes.fromhex(args[1]); jobs.setdefault((s,name),raw)
# First 20 distinct per suite + all E3 docs, deterministic. Both observers.
chosen=[]
for suite in sorted(set(k[0] for k in jobs)):
 chosen.extend((s,n,b) for (s,n),b in list((x for x in jobs.items() if x[0][0]==suite))[:20])
for p in sorted((root/'inputs/compiler/m2/editions/E3/tests/documents').glob('*.json')):
 chosen.append(('E3tests',p.name,p.read_bytes()))
print('planned distinct starts',len(chosen),flush=True)
ev=str(root/'build/evaluator');counts=collections.Counter(); failures=0
for suite,name,raw in chosen:
 for obs in ['ordinary','linked-exact']:
  with tempfile.TemporaryDirectory(dir=root) as t:
   t=P(t); start=t/'start.json';start.write_bytes(raw)
   try:
    s,why,d=r.run(start,t/'run',ev,obs)
    pg=inspect(t/'run')
    p=subprocess.run([ev,r.key(raw),obs,'program-stdin',str(len(raw))],input=raw,capture_output=True,timeout=20)
    same=p.stdout==(t/'run/record.jsonl').read_bytes() and p.stderr==(t/'run/stderr.txt').read_bytes() and p.returncode==s['exit']
    L=o.Lines(raw,obs)
    for l in p.stdout.splitlines(True):L.accept(l)
    refu=bool(p.returncode==2 and p.stderr and not p.stdout)
    old_end=o.ending(dict(timed_out=False,stdin_complete=True,exit=p.returncode,record=dict(bytes=len(p.stdout)),stderr=dict(bytes=len(p.stderr))),L,refu)
    counts[(suite,s['ended'],pg,same,old_end)]+=1
    if old_end=='incomplete' and s['ended']!='unfinished' and failures<20:
     print('old_false_negative',suite,name,obs,s['ended'],L.error,flush=True); failures+=1
    if pg!=s['ended'] or not same:print('difference',suite,name,obs,s['ended'],pg,same,flush=True)
   except Exception as e:print('ERROR',suite,name,obs,type(e).__name__,str(e)[:80],flush=True)
print('RESULT',sum(counts.values()),'old_examples',failures,flush=True)
for k,v in sorted(counts.items()):print(v,k)
