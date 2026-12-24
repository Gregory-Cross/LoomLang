"""Separate counter-control: artificial width8 and raised walk512; real length is bounded by host int."""
import panel,twin,pathlib,tempfile,shutil,json,sys
q=panel.q;base=q/'twin-e4'
with tempfile.TemporaryDirectory(dir=q) as t:
 dst=pathlib.Path(t)
 for p in base.iterdir():
  if p.suffix in ('.ml','.mli','.cmo','.cmi'):shutil.copy2(p,dst/p.name)
 p=dst/'program.ml';s=p.read_text();assert s.count('let walk_bound = 24')==1;p.write_text(s.replace('let walk_bound = 24','let walk_bound = 512',1))
 twin.build(dst,'program')
 for n in (127,128,256):
  d=panel.base('e4',f'length-{n}',{'r':['length','a'],'a':['local','d.p']},{'x':['tuple',['y']*n],'y':1})
  b=panel.raw(d)
  print(json.dumps(panel.report(d['start'],b,0,'length-dominance',dst/'evaluator',q/'official-e4')),flush=True)
