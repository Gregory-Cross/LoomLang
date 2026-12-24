"""Resolve bound JSON to exact Lean AST, preserving all names/occurrences/slots.
Independent frame checker is separate. No runtime or solver.
"""
import pathlib,json,sys
p=pathlib.Path(sys.argv[1]);o=pathlib.Path(sys.argv[2]);a=json.loads(p.read_text());defs=a['program']['definitions'];names=list(defs);pool=a['pool'];counts=dict(a['declarations']);counts.update(order=3,option=2,truth=2)
S=lambda x:json.dumps(x,ensure_ascii=False)
def vc(c):return f'⟨{S(c)},{counts[c]}⟩'
def value(k):
 v=pool[k]
 if isinstance(v,int):return f'(.nat {v})'
 if v[0]=='tuple':return '(.tuple ['+','.join(value(a)for a in v[1])+'])'
 if v[0]=='case':assert counts[v[1]]==v[2];return f'(.case {vc(v[1])} {v[3]} {value(v[4])})'
 raise ValueError(v)
out=['import Shelf4.Meaning','namespace LoomE4.LinearGraph651','set_option maxRecDepth 100000']
for n,d in defs.items():
 visited=set()
 def go(s,env):
  assert s not in visited;visited.add(s)
  x=d['sites'][s];k=x[0];t=f'⟨{S(n)},{S(s)}⟩';child=lambda s:go(s,env)
  if k=='local':return f'(.loc {t} {env.index(x[1])})'
  if k=='literal':return f'(.lit {t} {value(x[1])})'
  if k=='prim':return f'(.prim {t} .{x[1]} {child(x[2][0])} {child(x[2][1])})'
  if k=='call':return f'(.call {t} {names.index(x[1])} ['+','.join(map(child,x[2]))+'])'
  if k=='let':return f'(.letIn {t} {child(x[1])} {go(x[2],[n+"."+s]+env)})'
  if k=='tuple':return f'(.tup {t} ['+','.join(map(child,x[1]))+'])'
  if k=='get':return f'(.get {t} {child(x[1])} {child(x[2])})'
  if k=='length':return f'(.len {t} {child(x[1])})'
  if k=='case':return f'(.cas {t} {vc(x[1])} {x[2]} {child(x[3])})'
  if k=='case_of':
   subj=child(x[1]);arms=','.join(f'({j},{go(b,[n+"."+s+".b"+str(i)]+env)})'for i,(j,b) in enumerate(x[3]));els='none' if x[4]is None else '(some '+child(x[4])+')'
   return f'(.caseOf {t} {subj} {vc(x[2])} [{arms}] {els})'
  raise ValueError(k)
 b=go(d['root'],[n+'.'+x for x in d['parameters']]);assert visited==set(d['sites'])
 out+= [f'def body_{n} : Expr := {b}',f'def def_{n}:Def := ⟨{S(n)},{len(d["parameters"])},.plain body_{n}⟩']
ds=','.join('def_'+n for n in names)
choices=','.join(vc(c)for c,_ in a['declarations'])
out += [f'def program:Program := ⟨[{choices}],[{ds}],{names.index(a["program"]["entry"])}⟩','end LoomE4.LinearGraph651']
o.write_text('\n'.join(out)+'\n')
