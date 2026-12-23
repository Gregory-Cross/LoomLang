from pathlib import Path
import importlib.util,json,hashlib,sys
p=Path(__file__).resolve().parent
s=importlib.util.spec_from_file_location('base',p.parent/'base-candidates.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
def make(name,pool,sites,root):
 d=m.start(name,pool,sites,root);d['grant']={'W':100000,'C':10000};return d
def candidates():
 # Observed maxima syntax: tuple 10, definition names 17 bytes, site names 8, parameter 16, rules 5, arms 3, JSON integer width 129.
 for n in (10,11,12):
  yield make(f'tuple-{n}',{'a':2},{**{f'x{i}':['local','d.p'] for i in range(n)},'r':['tuple',[f'x{i}' for i in range(n)]]},'r')
  yield make(f'length-{n}',{'a':['tuple',['v']*n],'v':2},{'a':['local','d.p'],'r':['length','a']},'r')
  for k in (n-1,n):
   yield make(f'get-{n}-{k}',{'a':['tuple',['v']*n],'v':2,'b':k},{'a':['local','d.p'],'b':['literal','b'],'r':['get','a','b']},'r')
 for w in (129,130,144):
  for op in ('add','sub','compare'):
   yield make(f'{op}-{w}',{'a':2**(w-1),'b':2**(w-1)-1},{'a':['local','d.p'],'b':['literal','b'],'r':['prim',op,['a','b']]},'r')
 for length in (8,9,18,32):
  x='x'*length
  yield make(f'site-{length}',{'a':2},{x:['local','d.p']},x)
 for n in (16,17,18):
  ps=[f'p{i}' for i in range(n)]
  d=make(f'parameters-{n}',{'a':2},{**{f'x{i}':['local','d.p'] for i in range(n)},'root':['call','callee',[f'x{i}' for i in range(n)]]},'root')
  d['program']['definitions']['callee']={'parameters':ps,'sites':{'r':['local','callee.'+ps[-1]]},'root':'r'}
  yield d
for d in candidates():
 (p/'documents'/f"{d['start']}.json").write_text(json.dumps(d,separators=(',',':'))+'\n')
(p/'selection.json').write_text(json.dumps({x.name:hashlib.sha256(x.read_bytes()).hexdigest() for x in sorted((p/'documents').glob('*.json'))},indent=2)+'\n')
