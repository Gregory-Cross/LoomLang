"""Independent traversal of emitted JSON definitions, not a call to AST generator."""
from native import program
from drawer import NAMES
from pathlib import Path
def read(d,k):
 D=d['program']['definitions'][k];pool=d['pool']
 def value(k):
  v=pool[k]
  if type(v)==int:return f'(.nat {v})'
  if v[0]=='tuple':return '(.tuple ['+', '.join(value(x) for x in v[1])+'])'
  if v[0]=='case':return f'(.case ⟨"{v[1]}", {v[2]}⟩ {v[3]} {value(v[4])})'
  raise ValueError(v)
 seen=set()
 def walk(q,env):
  assert q not in seen;seen.add(q);r=D['sites'][q];s=f'⟨name, "{q}"⟩'
  o=r[0]
  if o=='local':return f'(.loc {s} {env.index(r[1])})'
  if o=='literal':return f'(.lit {s} {value(r[1])})'
  if o=='prim':
   a,b=r[2];op={'and':'band'}.get(r[1],r[1]);return f'(.prim {s} .{op} {walk(a,env)} {walk(b,env)})'
  if o=='case':return f'(.cas {s} ⟨"{r[1]}",2⟩ {r[2]} {walk(r[3],env)})'
  if o=='get':return f'(.get {s} {walk(r[1],env)} {walk(r[2],env)})'
  if o=='case_of':
   subject=walk(r[1],env);arms=', '.join(f'({j}, {walk(a,[k+"."+q]+env)})' for j,a in r[3]);other=walk(r[4],env)
   return f'(.caseOf {s} {subject} ⟨"{r[2]}",3⟩ [{arms}] (some {other}))'
  raise ValueError(r)
 term=walk(D['root'],[k+'.'+p for p in D['parameters']])
 assert len(seen)==len(D['sites']);return term
if __name__=='__main__':
 text=Path(__file__).with_name('Drawer.lean').read_text()
 for k in NAMES:
  d=program(k);a=read(d,k);line=next(s for s in text.splitlines() if s.startswith('def body_'+k+' '))
  assert a==line.split(':= ',1)[1];print(k,len(d['program']['definitions'][k]['sites']),'exact graph MATCH')
