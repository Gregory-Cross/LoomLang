"""Four definition mutants, all explicit frozen discriminants."""
import copy,json,sys
from pathlib import Path
from measure import run
from start import P
def mutate(name,site):
 p=copy.deepcopy(P);d=p['program']['definitions'][name];d['sites'][site]=['literal','one'];seen=set()
 def walk(s):
  if s in seen:return
  seen.add(s);r=d['sites'][s];k=r[0]
  if k in ('prim','call'):children=r[2]
  elif k in ('get','let'):children=r[1:]
  elif k=='length':children=r[1:2]
  elif k=='case_of':children=[r[1],*[b for _,b in r[3]],*([r[4]] if r[4] else [])]
  else:children=[]
  for x in children:walk(x)
 walk(d['root']);d['sites']={s:r for s,r in d['sites'].items() if s in seen};return p
if __name__=='__main__':
 ev=Path(sys.argv[1]).resolve();lock=Path(sys.argv[2]).resolve()
 for id,fn,site,v in [('D1-odd','gate','s11',[17,2,3,3]),('D2-small','gate','s17',[15,7,1,14]),('D3-relation','gate','s21',[15,1,1,14]),('D4-residue','strong','s0',[9,1,3,2])]:
  for arm,prog,exp in [('healthy',P,False),('mutant',mutate(fn,site),True)]:
   print(json.dumps(run(v,id+'-'+arm,exp,ev,lock,program=prog)),flush=True)
