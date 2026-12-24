"""Independent exact source resolver for shelf11, no execution; declaration/name/arity checks."""
import pathlib,json,hashlib,sys
src=pathlib.Path(sys.argv[1]); raw=src.read_bytes();assert hashlib.sha256(raw).hexdigest()=='468b39531f802fae1ab26cf12bf0e3960bf02aacbc49eacade285959e3f093bf'
x=json.loads(raw); D=x['program']['definitions']; names=list(D); choices={'option':2,'order':3,'truth':2,**dict(x['declarations'])}
def quote(s): return json.dumps(s,ensure_ascii=False)
def choice(c): return f'⟨{quote(c)},{choices[c]}⟩'
def val(v):
 if type(v) is int: assert v>=0;return f'(.nat {v})'
 assert type(v) is list
 if v[0]=='tuple':return '(.tuple ['+', '.join(val(x['pool'][y]) for y in v[1])+'])'
 if v[0]=='case':
  _,n,c,i,p=v;assert choices[n]==c and 0<=i<c
  return f'(.case {choice(n)} {i} {val(x["pool"][p])})'
 raise ValueError(v)
def site(d,o):return f'⟨{quote(d)},{quote(o)}⟩'
def expr(d,o,env,visited):
 assert o not in visited,(d,o);visited.append(o);v=D[d]['sites'][o];tag=v[0];s=site(d,o)
 e=lambda q,env2=env:expr(d,q,env2,visited)
 if tag=='local':return f'(.loc {s} {env.index(v[1])})'
 if tag=='literal':return f'(.lit {s} {val(x["pool"][v[1]])})'
 if tag=='let':return f'(.letIn {s} {e(v[1])} {e(v[2],[d+"."+o]+env)})'
 if tag=='get':return f'(.get {s} {e(v[1])} {e(v[2])})'
 if tag=='length':return f'(.len {s} {e(v[1])})'
 if tag=='prim':assert v[1] in ('add','sub','compare') and len(v[2])==2;return f'(.prim {s} .{v[1]} {e(v[2][0])} {e(v[2][1])})'
 if tag=='call':
  assert len(v[2])==len(D[v[1]]['parameters'])
  return f'(.call {s} {names.index(v[1])} ['+', '.join(e(z) for z in v[2])+'])'
 if tag=='tuple':return f'(.tup {s} ['+', '.join(e(z) for z in v[1])+'])'
 if tag=='case':assert 0<=v[2]<choices[v[1]];return f'(.cas {s} {choice(v[1])} {v[2]} {e(v[3])})'
 if tag=='case_of':
  assert len({j for j,_ in v[3]})==len(v[3]) and all(0<=j<choices[v[2]] for j,_ in v[3]); subject=e(v[1])
  arms=', '.join(f'({j},{e(b,[d+"."+o+".b"+str(k)]+env)})' for k,(j,b) in enumerate(v[3]))
  fallback='none' if v[4] is None else f'(some {e(v[4])})'
  return f'(.caseOf {s} {subject} {choice(v[2])} [{arms}] {fallback})'
 raise ValueError((d,o,v))
print('import LoomE3.Program\nnamespace LoomE3.ShelfPlanar\nset_option maxRecDepth 20000')
print('/- exact JSON SHA-256 '+hashlib.sha256(raw).hexdigest()+' -/')
count=0
for d in names:
 v=D[d]; visited=[]; e=expr(d,v['root'],[d+'.'+p for p in v['parameters']],visited); assert set(visited)==set(v['sites']);count+=len(visited)
 print(f'def {d}Body : Expr := {e}')
 print(f'def {d}Def : Def := ⟨{quote(d)}, {len(v["parameters"])}, .plain {d}Body⟩')
assert count==1424
print('def program : Program := ⟨['+', '.join(choice(c) for c,_ in x['declarations'])+'], ['+', '.join(c+'Def' for c in names)+f'], {names.index(x["program"]["entry"])}⟩')
print('end LoomE3.ShelfPlanar')
