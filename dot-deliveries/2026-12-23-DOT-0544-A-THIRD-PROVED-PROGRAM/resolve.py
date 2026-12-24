"""Small independent resolver of exact shelf 06 JSON. Only forms it contains.
No Lean evaluator, no hand-copied AST, no expected proof inputs."""
import json,hashlib,sys
from pathlib import Path
src=Path(sys.argv[1]);x=json.loads(src.read_text())
D=x['program']['definitions']; assert len(D)==1 and x['program']['entry']=='main'
def quote(s):return json.dumps(s,ensure_ascii=False)
def val(v):
 if isinstance(v,int):assert v>=0;return f'(.nat {v})'
 assert isinstance(v,list)
 if v[0]=='tuple':return '(.tuple ['+', '.join(val(y) for y in v[1])+'])'
 if v[0]=='case':
  _,name,count,i,payload=v;assert name in ('option','order','truth') and {'option':2,'order':3,'truth':2}[name]==count
  return f'(.case {name} {i} {val(x["pool"][payload])})'
 raise ValueError(v)
def site(d,o):return f'⟨{quote(d)},{quote(o)}⟩'
visited=[]
def expr(d,o,env):
 visited.append(o); v=D[d]['sites'][o];tag=v[0];s=site(d,o)
 if tag=='local':return f'(.loc {s} {env.index(v[1])})'
 if tag=='literal':return f'(.lit {s} {val(x["pool"][v[1]])})'
 if tag=='let':return f'(.letIn {s} {expr(d,v[1],env)} {expr(d,v[2],[d+"."+o]+env)})'
 if tag=='get':return f'(.get {s} {expr(d,v[1],env)} {expr(d,v[2],env)})'
 if tag=='prim':
  assert v[1] in ('add','compare','sub') and len(v[2])==2
  return f'(.prim {s} .{v[1]} {expr(d,v[2][0],env)} {expr(d,v[2][1],env)})'
 if tag=='case_of':
  assert v[2]=='order'
  subject=expr(d,v[1],env)
  arms=', '.join(f'({j},{expr(d,b,["<payload>"]+env)})' for j,b in v[3])
  fallback='none' if v[4] is None else f'(some {expr(d,v[4],env)})'
  return f'(.caseOf {s} {subject} {v[2]} [{arms}] {fallback})'
 raise ValueError(tag)
d='main';definition=D[d]; out=expr(d,definition['root'],[d+'.'+p for p in definition['parameters']])
assert set(visited)==set(definition['sites']) and len(visited)==len(set(visited))==16
print('import Shelf.DoubleStatement\nnamespace LoomE3.ShelfDouble\n')
print('/- JSON SHA-256 '+hashlib.sha256(src.read_bytes()).hexdigest()+'; 16 distinct written sites. -/')
print('def resolvedJSON : Program := ⟨[], [⟨"main", 1, .plain '+out+'⟩], 0⟩')
print('theorem exactJSON : program = resolvedJSON := rfl\nend LoomE3.ShelfDouble')
