"""Exact current runner's suite argument generation, only matched named fixtures."""
import ast,pathlib,json,hashlib,fcntl,sys
from pathlib import Path
from capture import capture,sha
p=Path('q0413');base=p/'inputs/reference/ocaml/run.py'
wanted={'OBSERVERS','PROGRAM_OBSERVERS','REFERENCE_RECORDS','REFERENCE_DIAGNOSTICS','PROGRAM_DIAGNOSTICS','sha256','fixture_arguments','load_fixture','grid_arguments','program_arguments','admission_arguments','b13_arguments','b13_author_arguments','SUITES'}
ns=[]
for n in ast.parse(base.read_text()).body:
 if isinstance(n,ast.FunctionDef)and n.name in wanted:ns.append(n)
 if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id in wanted for t in n.targets):ns.append(n)
e={'HERE':(p/'fixture-replay/reference/ocaml').resolve(),'Path':Path,'json':json,'hashlib':hashlib}
exec(compile(ast.Module(body=ns,type_ignores=[]),str(base),'exec'),e)
selected=list(e['SUITES']) if len(sys.argv)<2 else sys.argv[1:]
for suite in selected:
 if suite=='a3b':print('a3b NOT RUN: current hash mismatch');continue
 gen,expected=e['SUITES'][suite];fixtures={}
 plan=[(name,observer,args)for name,allowed,*args in gen(fixtures)for observer in allowed]
 assert len(plan)==expected
 full={}
 print('suite',suite,'count',expected,flush=True)
 # Per suite exclusive lock, paired old+joined under cap
 with open('loom-workshop-r5/build.lock','a')as lk,open(p/'runs'/('diag-suite-'+suite+'.jsonl'),'w')as f:
  fcntl.flock(lk,fcntl.LOCK_EX)
  sides=[hashlib.sha256(),hashlib.sha256()];size=[0,0];ds=[hashlib.sha256(),hashlib.sha256()];dsz=[0,0]
  for name,obs,args in plan:
   b=None
   if len(args)==2 and args[0]=='program'and len(args[1])>=120000:
    b=bytes.fromhex(args[1]);args=['program-stdin',str(len(b))]
   status=[];outputs=[]
   for i,exe in enumerate([p/'build/evaluator',p/'probe/build/evaluator']):
    r,x,y=capture(exe,[name,obs,*args],b,timeout=12)
    status.append(r);outputs.append((x,y));sides[i].update(x);size[i]+=len(x);ds[i].update(y);dsz[i]+=len(y)
   same=outputs[0][0]==outputs[1][0] and status[0]['exit']==status[1]['exit']and all(not r['incomplete']for r in status)
   print(json.dumps(dict(suite=suite,name=name,observer=obs,same_canonical=same,same_diagnostic=outputs[0][1]==outputs[1][1],old=status[0],probe=status[1]),ensure_ascii=False),file=f)
  seal=e['REFERENCE_RECORDS'][suite][None]
  expected=[e['REFERENCE_DIAGNOSTICS']['regular'][suite][None],e['PROGRAM_DIAGNOSTICS'][suite] if suite in e['PROGRAM_DIAGNOSTICS'] else e['REFERENCE_DIAGNOSTICS']['probe'][suite][None]]
  print(json.dumps(dict(suite=suite,bytes=size,hashes=[h.hexdigest() for h in sides],expected=seal,diagnostic_bytes=dsz,diagnostic_hashes=[h.hexdigest()for h in ds],diagnostic_expected=expected)),flush=True)
