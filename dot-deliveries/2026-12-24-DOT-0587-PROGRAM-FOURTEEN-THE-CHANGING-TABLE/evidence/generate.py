import json,pathlib,sys
path=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2]);p=json.loads(path.read_text())
defs=p['program']['definitions']; names=list(defs); decl=dict(p['declarations'])
decl.update({'order':3,'option':2})
s=json.dumps; arr=lambda xs:'['+', '.join(xs)+']'
ch=lambda x:'⟨'+s(x)+', '+str(decl[x])+'⟩'
def val(v):
 if isinstance(v,int):return f'(.nat {v})'
 if v[0]=='tuple':return '(.tuple '+arr(val(x) for x in v[1])+')'
 if v[0]=='case':return f'(.case {ch(v[1])} {v[3]} {val(p["pool"][v[4]])})'
 raise ValueError(v)
def pattern(x):
 if x[0]=='var':return '.var',[x[1]]
 if not x[3]:return f'(.con0 {ch(x[1])} {x[2]})',[]
 assert len(x[3])==1
 a,bs=pattern(x[3][0]);return f'(.con1 {ch(x[1])} {x[2]} {a})',bs
rows=[];eqs=[]
for n,d in defs.items():
 seen=set(); sites=d['sites']
 def expr(site,env):
  assert site not in seen;seen.add(site);x=sites[site];t=x[0];a=f'⟨{s(n)}, {s(site)}⟩'
  e=lambda z:expr(z,env)
  if t=='literal':return f'(.lit {a} {val(p["pool"][x[1]])})'
  if t=='local':return f'(.loc {a} {env.index(x[1])})'
  if t=='call':return f'(.call {a} {names.index(x[1])} {arr(e(z) for z in x[2])})'
  if t=='get':return f'(.get {a} {e(x[1])} {e(x[2])})'
  if t=='prim':return f'(.prim {a} .{x[1]} {e(x[2][0])} {e(x[2][1])})'
  if t=='tuple':return f'(.tup {a} {arr(e(z) for z in x[1])})'
  if t=='case':return f'(.cas {a} {ch(x[1])} {x[2]} {e(x[3])})'
  if t=='case_of':
   sub=e(x[1]); arms=arr(f'({j}, {expr(v,["!payload"]+env)})' for j,v in x[3]); els=f'(some {e(x[4])})' if x[4] is not None else 'none'
   return f'(.caseOf {a} {sub} {ch(x[2])} {arms} {els})'
  raise ValueError(x)
 if 'root' in d:
  b=expr(d['root'],[f'{n}.{x}' for x in d['parameters']]); ty='Expr'; body='.plain'
 else:
  rs=[]
  for j,r in enumerate(d['rules']):
   pats=[];bs=[]
   for pat in r['patterns']:
    a,v=pattern(pat);pats.append(a);bs+=v
   rs.append('⟨'+arr(pats)+', '+expr(r['body'],[f'{n}.r{j}.{x}' for x in bs])+'⟩')
  b=arr(rs);ty='List Rule';body='.ruled'
 assert seen==set(sites),n
 bn=f'body_{n}';dn=f'def_{n}'
 rows.append(f'def {bn} : {ty} :=\n  {b}\ndef {dn} : Def := ⟨{s(n)}, {len(d["parameters"])}, {body} {bn}⟩\n')
 rhs=f'ev program.value vs {bn}' if ty=='Expr' else f'((firstMatch {bn} vs).bind fun r => ev program.value r.1 r.2)'
 eqs.append(f'theorem {n}_value (vs : List Value) : program.value {names.index(n)} vs = {rhs} :=\n  value_{"plain" if ty=="Expr" else "ruled"} (d := {dn}) rfl rfl\n')
out.write_text('import Shelf.Reading\nnamespace LoomE3.TableShelf\nopen LoomE3\nset_option maxRecDepth 10000\n'+'\n'.join(rows)+f'\ndef program : Program := ⟨{arr(ch(n) for n,_ in p["declarations"])}, {arr("def_"+n for n in names)}, {names.index(p["program"]["entry"])}⟩\n'+'\n'.join(eqs)+'end LoomE3.TableShelf\n')
