"""Translate the frozen ordinary checker into the exact resolved E4 AST."""
import json,sys
from pathlib import Path
h=Path(__file__).parent
t=json.loads((h/'program.json').read_text())
defs=t['program']['definitions']; names=list(defs);pool=t['pool'];choices={'truth':2,'order':3,'option':2,**dict(t['declarations'])}
def S(x):return json.dumps(x,ensure_ascii=False)
def ls(x):return '['+', '.join(x)+']'
def choice(c):return '⟨'+S(c)+','+str(choices[c])+'⟩'
def val(k):
 v=pool[k]
 if type(v) is int:return f'(.nat {v})'
 if v[0]=='tuple':return '(.tuple '+ls(map(val,v[1]))+')'
 assert v[0]=='case' and v[2]==choices[v[1]]
 return f'(.case {choice(v[1])} {v[3]} {val(v[4])})'
def body(d):
 z=defs[d];sites=z['sites'];visited=set()
 def go(s,env):
  assert s not in visited;visited.add(s);v=sites[s];op=v[0];site='⟨'+S(d)+','+S(s)+'⟩'
  E=lambda s:go(s,env)
  if op=='local':return f'(.loc {site} {env.index(v[1])})'
  if op=='literal':return f'(.lit {site} {val(v[1])})'
  if op=='prim':return f'(.prim {site} .{v[1]} {E(v[2][0])} {E(v[2][1])})'
  if op=='call':return f'(.call {site} {names.index(v[1])} {ls(map(E,v[2]))})'
  if op=='tuple':return f'(.tup {site} {ls(map(E,v[1]))})'
  if op=='get':return f'(.get {site} {E(v[1])} {E(v[2])})'
  if op=='length':return f'(.len {site} {E(v[1])})'
  if op=='let':return f'(.letIn {site} {E(v[1])} {go(v[2],[d+"."+s]+env)})'
  if op=='case_of':
   subj=E(v[1]);arms=ls(f'({j}, {go(a,[d+"."+s+".b"+str(i)]+env)})' for i,(j,a) in enumerate(v[3]))
   els='none' if v[4] is None else '(some '+E(v[4])+')'
   return f'(.caseOf {site} {subj} {choice(v[2])} {arms} {els})'
  raise ValueError(op)
 root=go(z['root'],[d+'.'+p for p in z['parameters']]);assert visited==set(sites);return root
out=['import LoomE4.Rules','namespace LoomE4.SOS662','set_option maxRecDepth 20000']
for d in names:
 out.append(f'def {d}Body : Expr := {body(d)}')
 out.append(f'def {d}Def : Def := ⟨{S(d)}, {len(defs[d]["parameters"])}, .plain {d}Body⟩')
out.append(f'def program : Program := ⟨[], {ls(d+"Def" for d in names)}, {names.index(t["program"]["entry"])}⟩')
out.append('end LoomE4.SOS662')
Path(sys.argv[1]).write_text('\n'.join(out)+'\n')
