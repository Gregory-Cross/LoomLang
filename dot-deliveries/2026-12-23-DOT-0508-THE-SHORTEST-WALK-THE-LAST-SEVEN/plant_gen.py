# Generate only the changed bodies from the bound shelf, not a full duplicated program.
import json,sys,pathlib,tempfile,subprocess
g,s=map(pathlib.Path,sys.argv[1:3]); d=json.loads(s.read_text())
for name,fn,site in [('SkipAdj','walk','s020'),('SkipId','walk','s009'),('SkipLen','boundedWalk','s004'),('MaskYes','mask','s000'),('PotYes','pot','s000'),('EdgeYes','edgesValid','s000')]:
 p=json.loads(s.read_text()); p['program']['definitions'][fn]['sites'][site]=['literal','true']
 with tempfile.NamedTemporaryFile(mode='w',suffix='.json') as f:
  json.dump(p,f);f.flush()
  src=subprocess.check_output([sys.executable,str(g),f.name],text=True)
  ls=src.splitlines()
  i=ls.index(f'def {fn}Body : Expr :=')
  print(f'def {name}Body : Expr :=\n'+ls[i+1])
  index=sorted(d['program']['definitions']).index(fn)
  arity=len(d['program']['definitions'][fn]['parameters'])
  print(f'def {name}Program : Program := {{ program with defs := program.defs.set {index} ⟨"{fn}",{arity},.plain {name}Body⟩ }}')
