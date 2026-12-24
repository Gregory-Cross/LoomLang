"""Exact 0550 628 selections, both observers; no raw record retention."""
import collections,importlib.util,json,pathlib,runpy,subprocess,tempfile,sys,hashlib,resource
from page_checker import inspect
import run_sheet as r
P=pathlib.Path;root=P(sys.argv[1]).resolve();ev=P(sys.argv[2]).resolve();assert hashlib.sha256(ev.read_bytes()).hexdigest()=='eea5f67072f0fefebd120d7839e8237c3714d56078f7d3474d95b33f7adcc840'
ref=runpy.run_path(str(root/'inputs/reference/ocaml/run.py'));jobs={}
for s,(gen,_) in ref['SUITES'].items():
 for name,ob,*args in gen({}):
  if args[0]=='program':jobs.setdefault((s,name),bytes.fromhex(args[1]))
chosen=[]
for suite in sorted(set(k[0] for k in jobs)):
 chosen.extend((s,n,b) for (s,n),b in list((x for x in jobs.items() if x[0][0]==suite))[:20])
for p in sorted((root/'inputs/compiler/m2/editions/E3/tests/documents').glob('*.json')):chosen.append(('E3tests',p.name,p.read_bytes()))
assert len(chosen)==628
print('planned',len(chosen),flush=True);counts=collections.Counter();issues=[]
for suite,name,raw in chosen:
 for obs in ['ordinary','linked-exact']:
  with tempfile.TemporaryDirectory(dir=root) as t:
   t=P(t);start=t/'start.json';start.write_bytes(raw)
   try:
    s,why,d=r.run(start,t/'run',ev,obs);pg=inspect(t/'run')
    # Standalone same counted-start API, byte capture limited at caller.
    with tempfile.TemporaryFile() as f,tempfile.TemporaryFile() as e:
     p=subprocess.run([str(ev),r.key(raw),obs,'program-stdin',str(len(raw))],input=raw,stdout=f,stderr=e,timeout=20,preexec_fn=lambda:resource.setrlimit(resource.RLIMIT_FSIZE,(8_000_000,8_000_000)))
     f.seek(0);e.seek(0);same=f.read()==(t/'run/record.jsonl').read_bytes() and e.read()==(t/'run/stderr.txt').read_bytes() and p.returncode==s['exit']
    counts[suite,s['ended'],pg,same]+=1
    if s['ended']!=pg or not same:issues.append((suite,name,obs,s['ended'],pg,same))
   except Exception as e:issues.append((suite,name,obs,type(e).__name__))
print('RESULT',sum(counts.values()),'issues',len(issues),flush=True)
for k,v in sorted(counts.items()):print(v,k)
for x in issues:print('ISSUE',x)
