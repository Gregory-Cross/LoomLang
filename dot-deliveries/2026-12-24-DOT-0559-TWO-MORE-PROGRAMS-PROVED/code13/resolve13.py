"""Independent exact source resolver for the fixed shelf13 forms."""
import json,hashlib,sys,pathlib
p=pathlib.Path(sys.argv[1]);x=json.loads(p.read_text());D=x['program']['definitions'];names=list(D)
def q(s):return json.dumps(s,ensure_ascii=False)
counts=dict(x['declarations']+[['truth',2],['order',3],['option',2]])
def choice(n):return f'⟨{q(n)},{counts[n]}⟩'
def val(v):
 if type(v)==int:assert v>=0;return f'(.nat {v})'
 if v[0]=='tuple':return '(.tuple ['+', '.join(val(x['pool'][a]) for a in v[1])+'])'
 assert v[0]=='case';_,n,c,i,p=v;assert cheq(n,c)
 return f'(.case {choice(n)} {i} {val(x["pool"][p])})'
def cheq(n,c):return counts[n]==c
def expr(d,o,env,seen):
 seen.append(o);a=D[d]['sites'][o];s=f'⟨{q(d)},{q(o)}⟩';t=a[0]
 e=lambda z:expr(d,z,env,seen)
 if t=='local':return f'(.loc {s} {env.index(a[1])})'
 if t=='literal':return f'(.lit {s} {val(x["pool"][a[1]])})'
 if t=='let':return f'(.letIn {s} {e(a[1])} {expr(d,a[2],[d+"."+o]+env,seen)})'
 if t=='get':return f'(.get {s} {e(a[1])} {e(a[2])})'
 if t=='length':return f'(.len {s} {e(a[1])})'
 if t=='prim':return f'(.prim {s} .{a[1]} '+ ' '.join(e(z) for z in a[2])+')'
 if t=='call':return f'(.call {s} {names.index(a[1])} ['+', '.join(e(z) for z in a[2])+'])'
 if t=='tuple':return f'(.tup {s} ['+', '.join(e(z) for z in a[1])+'])'
 if t=='case':return f'(.cas {s} {choice(a[1])} {a[2]} {e(a[3])})'
 if t=='case_of':
  arms=', '.join(f'({j},{expr(d,b,[d+"."+o+".b"+str(j)]+env,seen)})' for j,b in a[3])
  fallback='none' if a[4] is None else f'(some {e(a[4])})'
  return f'(.caseOf {s} {e(a[1])} {choice(a[2])} [{arms}] {fallback})'
 raise ValueError(a)
print('import LoomE3.Rules\nnamespace LoomE3.ShelfCode\nset_option maxRecDepth 30000')
print('/- exact JSON SHA256 '+hashlib.sha256(p.read_bytes()).hexdigest()+' -/')
n=0
for d in names:
 a=D[d];seen=[];body=expr(d,a['root'],[d+'.'+p for p in a['parameters']],seen)
 assert set(seen)==set(a['sites']) and len(seen)==len(set(seen)),d
 n+=len(seen)
 print(f'def {d}Body : Expr := {body}\ndef {d}Def : Def := ⟨{q(d)}, {len(a["parameters"])}, .plain {d}Body⟩')
print('def program : Program := ⟨['+', '.join(choice(n) for n,c in x['declarations'])+'], ['+', '.join(d+'Def' for d in names)+f'], {names.index(x["program"]["entry"])}⟩')
print('/- exactly '+str(n)+' written sites -/\nend LoomE3.ShelfCode')
