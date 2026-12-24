"""Independently translate only the exact shelf 08 forms into named Lean E3 AST."""
import json,hashlib,sys
from pathlib import Path
src=Path(sys.argv[1]);x=json.loads(src.read_text());D=x['program']['definitions'];names=list(D)
def q(s):return json.dumps(s,ensure_ascii=False)
def choice(n):return f'⟨{q(n)},{dict(x["declarations"]+[[a,b] for a,b in [("order",3),("truth",2),("option",2)]])[n]}⟩'
def val(v):
 if type(v)==int:assert v>=0;return f'(.nat {v})'
 if v[0]=='tuple':return '(.tuple ['+', '.join(val(x['pool'][y]) for y in v[1])+'])'
 assert v[0]=='case';_,n,c,i,p=v;return f'(.case {choice(n)} {i} {val(x["pool"][p])})'
def expr(d,o,env,seen):
 seen.append(o);v=D[d]['sites'][o];s=f'⟨{q(d)},{q(o)}⟩';tag=v[0]
 e=lambda z:expr(d,z,env,seen)
 if tag=='local':return f'(.loc {s} {env.index(v[1])})'
 if tag=='literal':return f'(.lit {s} {val(x["pool"][v[1]])})'
 if tag=='let':return f'(.letIn {s} {e(v[1])} {expr(d,v[2],[d+"."+o]+env,seen)})'
 if tag=='get':return f'(.get {s} {e(v[1])} {e(v[2])})'
 if tag=='length':return f'(.len {s} {e(v[1])})'
 if tag=='prim':return f'(.prim {s} .{v[1]} '+ ' '.join(e(z) for z in v[2])+')'
 if tag=='call':return f'(.call {s} {names.index(v[1])} ['+', '.join(e(z) for z in v[2])+'])'
 if tag=='tuple':return f'(.tup {s} ['+', '.join(e(z) for z in v[1])+'])'
 if tag=='case_of':
  arms=', '.join(f'({j},{expr(d,b,[d+"."+o+".b"+str(j)]+env,seen)})' for j,b in v[3])
  fallback='none' if v[4] is None else f'(some {e(v[4])})'
  return f'(.caseOf {s} {e(v[1])} {choice(v[2])} [{arms}] {fallback})'
 raise ValueError(v)
print('import LoomE3.Rules\nnamespace LoomE3.ShelfPrime\nset_option maxRecDepth 20000')
print('/- exact JSON SHA256 '+hashlib.sha256(src.read_bytes()).hexdigest()+' -/')
total=0
for d in names:
 definition=D[d];seen=[];body=expr(d,definition['root'],[d+'.'+p for p in definition['parameters']],seen)
 assert set(seen)==set(definition['sites']) and len(seen)==len(set(seen)),(d,len(seen))
 total+=len(seen)
 print(f'def {d}Body : Expr := {body}\ndef {d}Def : Def := ⟨{q(d)}, {len(definition["parameters"])}, .plain {d}Body⟩')
print('def program : Program := ⟨['+', '.join(choice(n) for n,c in x['declarations'])+'], ['+', '.join(d+'Def' for d in names)+f'], {names.index(x["program"]["entry"])}⟩')
print('/- exactly '+str(total)+' distinct sites -/\nend LoomE3.ShelfPrime')
