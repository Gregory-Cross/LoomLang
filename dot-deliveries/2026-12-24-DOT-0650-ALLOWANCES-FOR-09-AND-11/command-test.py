"""Candidate entry arithmetic and ordinary shape checks; no evaluator invocation."""
from pathlib import Path
import sys,json,importlib.util
D=Path(__file__).resolve().parent
sys.path[:0]=[str(D),str(D/'program13')]
from allow_walk650 import entry as walk,GRAPH_SHA256 as W
from allow_code650 import entry as code,GRAPH_SHA256 as K
root=Path(sys.argv[1]);src=root/'examples/run.py'
spec=importlib.util.spec_from_file_location('bound_run',src);r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r)
for program,kind,sha,ent in [('09-shortest-walk','shortest',W,walk),('13-code-distance','code',K,code)]:
 for i in (1,2):
  x=json.loads((root/'examples'/program/f'input-{i}.json').read_text());v,_=r.adapt(kind,x['data'])
  pair=ent(program,sha,v);assert pair is not None
  print(program,i,pair)
  assert ent(program,'0'*64,v) is None
  assert ent(program,sha,()) is None
# Right and false mathematics stay in the domain, never certified by this formula.
for cert in [(1,(1,0)),(1,(1,1)),(2,1,(),(1,),(2,)),(2,0,(),(1,),(0,))]:
 v=(2,1,2,((1,1,(0,1)),(1,2,(1,0))),cert);p=walk('09-shortest-walk',W,v);assert p is not None
 print('raw ordinary mode',cert[0],'grant',p)
print('PASS candidate entries; actual existing command/installation not run')
