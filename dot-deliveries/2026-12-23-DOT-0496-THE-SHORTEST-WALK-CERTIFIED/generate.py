# Translate the pinned source literally, independently of Decode.
import json, pathlib, sys
p=json.load(open(sys.argv[1]))
defs=p['program']['definitions']; indices={k:i for i,k in enumerate(sorted(defs))}
def q(s):return json.dumps(s)
def choice(k,n=None):
 if k in ('truth','option','order'):return k
 return '⟨'+q(k)+', '+str(n or dict(p['declarations'])[k])+'⟩'
def val(k):
 x=p['pool'][k]
 if isinstance(x,int):return f'(.nat {x})'
 if x[0]=='tuple':return '(.tuple ['+', '.join(map(val,x[1]))+'])'
 if x[0]=='case':return f'(.case {choice(x[1],x[2])} {x[3]} {val(x[4])})'
 raise ValueError(x)
def encode(k,s,env):
 a=defs[k]['sites'][s]; tag=a[0]; site=f'⟨{q(k)}, {q(s)}⟩'
 enc=lambda r:encode(k,r,env)
 ls=lambda l:'['+', '.join(map(enc,l))+']'
 op={'local': 'loc','literal':'lit','let':'letIn','tuple':'tup','case':'cas','case_of':'caseOf','length':'len'}.get(tag,tag)
 if tag=='local': tail=str(env.index(a[1]))
 elif tag=='literal':tail=val(a[1])
 elif tag=='let':tail=enc(a[1])+' '+encode(k,a[2],[k+'.'+s]+env)
 elif tag=='call':tail=str(indices[a[1]])+' '+ls(a[2])
 elif tag=='tuple':tail=ls(a[1])
 elif tag=='case':tail=choice(a[1])+' '+str(a[2])+' '+enc(a[3])
 elif tag=='case_of':
  arms='['+', '.join(f'({j}, {encode(k,r,[k+"."+s]+env)})' for j,r in a[3])+']'
  tail=enc(a[1])+' '+choice(a[2])+' '+arms+' '+('none' if a[4] is None else '(some '+encode(k,a[4],[k+'.'+s]+env)+')')
 elif tag=='prim':tail='.'+a[1]+' '+ ' '.join(map(enc,a[2]))
 elif tag in ('length','get'):tail=' '.join(map(enc,a[1:]))
 else:raise ValueError(a)
 return f'(.{op} {site} {tail})'
print('import LoomE3.Programs.Edges\nnamespace LoomE3.ShortestShelf')
for k,i in indices.items():
 body=encode(k,defs[k]['root'],[k+'.'+x for x in defs[k]['parameters']])
 print(f'def {k}Body : Expr :=\n  {body}\n')
print('def program : Program := ⟨['+', '.join(choice(k,n) for k,n in p['declarations'])+'], [')
print(',\n'.join(f'  ⟨{q(k)}, {len(defs[k]["parameters"])}, .plain {k}Body⟩' for k in indices)+f'], {indices[p["program"]["entry"]]}⟩')
print('end LoomE3.ShortestShelf')
