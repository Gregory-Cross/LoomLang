import pathlib,sys,json,hashlib
p=pathlib.Path(sys.argv[1]);b=p.read_bytes();assert hashlib.sha256(b).hexdigest()=='45a392e9b16e82e0b455e7bdae610807a2298b845d6913373d5046e3e99e5e2c'
j=json.loads(b);D=j['program']['definitions'];names=list(D);counts=dict(j['declarations']);counts.update(option=2,order=3,truth=2)
def s(x):return json.dumps(x)
def c(n):return f'⟨{s(n)},{counts[n]}⟩'
def val(v):
 if type(v)==int:return f'(.nat {v})'
 if v[0]=='tuple':return '(.tuple ['+','.join(val(j['pool'][k]) for k in v[1])+'])'
 assert v[0]=='case';return f'(.case {c(v[1])} {v[3]} {val(j["pool"][v[4]])})'
def expr(name,k,scope):
 v=D[name]['sites'][k];t,*r=v;site=f'⟨{s(name)},{s(k)}⟩';own=name+'.'+k
 def e(a):return expr(name,a,scope)
 if t=='local':return f'(.loc {site} {scope.index(r[0])})'
 if t=='literal':return f'(.lit {site} {val(j["pool"][r[0]])})'
 if t=='let':return f'(.letIn {site} {e(r[0])} {expr(name,r[1],[own,*scope])})'
 if t=='prim':return f'(.prim {site} .{ {"and":"band","or":"bor","xor":"bxor"}.get(r[0],r[0])} {e(r[1][0])} {e(r[1][1])})'
 if t=='get':return f'(.get {site} {e(r[0])} {e(r[1])})'
 if t=='length':return f'(.len {site} {e(r[0])})'
 if t=='case':return f'(.cas {site} {c(r[0])} {r[1]} {e(r[2])})'
 if t=='call':return f'(.call {site} {names.index(r[0])} ['+','.join(e(a) for a in r[1])+'])'
 if t=='case_of':
  arms='['+','.join(f'({i},{expr(name,a,[own,*scope])})' for i,a in r[2])+']'
  extra='none' if r[3] is None else f'(some {e(r[3])})'
  return f'(.caseOf {site} {e(r[0])} {c(r[1])} {arms} {extra})'
 raise ValueError(v)
print('import Graph20\nnamespace LoomE4.Ramsey668\nset_option maxRecDepth 30000\n')
for name,d in D.items():
 print(f'def {name}Body : Expr := '+expr(name,d['root'],[name+'.'+a for a in d['parameters']]))
 print(f'def {name}Def : Def := ⟨{s(name)}, {len(d["parameters"])}, .plain {name}Body⟩')
print('def program : Program := ⟨['+','.join(c(n) for n,k in j['declarations'])+'], ['+','.join(n+'Def' for n in names)+f'], {names.index(j["program"]["entry"])}⟩')
print('end LoomE4.Ramsey668\nopen Lean Elab Command LoomE4\nrun_cmd do\n  let p ← match Graph668Reader.readGraph (← IO.FS.readFile "graph20.json") with\n    | .ok p => pure p\n    | .error e => throwError "graph read failed: {e}"\n  unless decide ((@repr _ LoomE4.instReprProgram p).pretty = (@repr _ LoomE4.instReprProgram Ramsey668.program).pretty) do throwError "graph differs"\n  logInfo m!"actual complete graph agrees: {p.defs.length} definitions"')
