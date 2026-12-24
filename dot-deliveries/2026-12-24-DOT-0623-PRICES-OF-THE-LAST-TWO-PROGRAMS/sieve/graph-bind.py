"""Independent natural-literal constructor reconstruction of one-shelf 19."""
import json,sys
from pathlib import Path
raw=json.loads(Path(sys.argv[1]).read_text());p=raw['program'];defs=p['definitions'];names=list(defs);pool=raw['pool']
assert raw['declarations']==[] and raw['builtin_pool']==[]
ops={'add':'add','sub':'sub','compare':'compare','shl':'shl','shr':'shr','and':'band','or':'bor','xor':'bxor','mul':'mul'}
def walk(n,s,env,seen):
 assert s not in seen;seen.add(s)
 r=defs[n]['sites'][s];k=r[0];site='⟨'+json.dumps(n)+','+json.dumps(s)+'⟩'
 def e(z,es=env):return walk(n,z,es,seen)
 if k=='local':o='loc '+site+' '+str(env.index(r[1]))
 elif k=='literal':
  v=pool[r[1]];assert type(v)==int and v>=0
  o='lit '+site+' (.nat '+str(v)+')'
 elif k=='prim':
  assert len(r[2])==2
  o='prim '+site+' .'+ops[r[1]]+' '+' '.join(e(s) for s in r[2])
 elif k=='call':
  o='call '+site+' '+str(names.index(r[1]))+' ['+','.join(e(s) for s in r[2])+']'
 elif k=='let':
  o='letIn '+site+' '+e(r[1])+' '+e(r[2],[n+'.'+s]+env)
 elif k=='case_of':
  assert r[2]=='order'
  arms=[]
  for i,(tag,z) in enumerate(r[3]):
   arms.append('('+str(tag)+','+e(z,[n+'.'+s+'.b'+str(i)]+env)+')')
  o='caseOf '+site+' '+e(r[1])+' ⟨"order",3⟩ ['+','.join(arms)+'] '+('(some '+e(r[4])+')' if r[4] is not None else 'none')
 else:raise ValueError(k)
 return '(.'+o+')'
out=['import Shelf4.Count.Program','namespace LoomE4.CountGraph623']
for n in names:
 d=defs[n];seen=set();expr=walk(n,d['root'],[n+'.'+a for a in d['parameters']],seen);assert seen==set(d['sites'])
 out.append('def body_'+n+' : Expr := '+expr)
 out.append('def def_'+n+' : Def := ⟨'+json.dumps(n)+','+str(len(d['parameters']))+',.plain body_'+n+'⟩')
out.append('def parsed : Program := ⟨[],['+','.join('def_'+n for n in names)+'],'+str(names.index(p['entry']))+'⟩')
out.append('theorem graphEq : parsed = CountGenerated.program := rfl\n#print axioms graphEq\nend LoomE4.CountGraph623')
Path(sys.argv[2]).write_text('\n'.join(out)+'\n')
