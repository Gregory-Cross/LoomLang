import json,sys
from pathlib import Path
out=Path(sys.argv[1])
base=Path(sys.argv[2])
q=lambda s:json.dumps(s,ensure_ascii=False)
for i,path in enumerate(sorted(base.glob('0[1-5]*/program.json')),1):
 d=json.loads(path.read_bytes());p=d['program'];ds=p['definitions'];names=list(ds)
 def value(ref):
  v=d['pool'][ref];assert isinstance(v,int);return f'(.nat {v})'
 def expr(n,sites,s,bind):
  t=sites[s];k=t[0];z=f'⟨{q(n)},{q(s)}⟩';f=lambda r,b=bind:expr(n,sites,r,b)
  if k=='local':return f'(.loc {z} {bind.index(t[1])})'
  if k=='literal':return f'(.lit {z} {value(t[1])})'
  if k=='prim':return f'(.prim {z} .{t[1]} {f(t[2][0])} {f(t[2][1])})'
  if k=='call':return f'(.call {z} {names.index(t[1])} [{",".join(f(r) for r in t[2])}])'
  if k=='length':return f'(.len {z} {f(t[1])})'
  if k=='get':return f'(.get {z} {f(t[1])} {f(t[2])})'
  if k=='case_of':
   assert t[2]=='order'
   arms=','.join(f'({j},{f(r,[f"{n}.{s}.b{a}"]+bind)})' for a,(j,r) in enumerate(t[3]))
   return f'(.caseOf {z} {f(t[1])} order [{arms}] (some {f(t[4])}))'
  raise Exception(t)
 s=['import Shelf4.Reading',f'namespace LoomE4.First{i:02}', 'set_option maxRecDepth 10000']
 for name in names:
  a=ds[name];sites=a['sites'];params=[name+'.'+v for v in a['parameters']]
  if 'rules' not in a:
   s.append(f'def body_{name} : Expr := {expr(name,sites,a["root"],params)}')
   s.append(f'def def_{name} : Def := ⟨{q(name)},{len(params)},.plain body_{name}⟩')
  else:
   rs=[]
   for j,r in enumerate(a['rules']):
    pat=r['patterns'][0]
    if pat[0]=='con':
     assert pat[1]=='option' and pat[2]==1 and pat[3]==[['var','v']]
     pattern='(.con1 option 1 .var)'; b=[f'{name}.r{j}.v']
    else:
     assert pat[0]=='var'; pattern='.var';b=[f'{name}.r{j}.{pat[1]}']
    rs.append(f'⟨[{pattern}],{expr(name,sites,r["body"],b)}⟩')
   s.append(f'def rules_{name} : List Rule := [{",".join(rs)}]')
   s.append(f'def def_{name} : Def := ⟨{q(name)},{len(params)},.ruled rules_{name}⟩')
 s.append(f'def program : Program := ⟨[],[{",".join("def_"+n for n in names)}],{names.index(p["entry"])}⟩')
 for j,n in enumerate(names):
  if 'rules' not in ds[n]:s.append(f'theorem {n}_value (vs:List Value) : program.value {j} vs=ev program.value vs body_{n} := value_plain (d:=def_{n}) rfl rfl')
  else:s.append(f'theorem {n}_value (vs:List Value) : program.value {j} vs=(firstMatch rules_{n} vs).bind (fun r=>ev program.value r.1 r.2) := value_ruled (d:=def_{n}) rfl rfl')
 s.append(f'end LoomE4.First{i:02}')
 (out/f'Program{i:02}.lean').write_text('\n'.join(s)+'\n')
