"""Exact constructor graph and compact semantic frames for either public candidate."""
import json,sys
from pathlib import Path
data=json.loads(Path(sys.argv[1]).read_text());D=data['program']['definitions'];names=list(D);pool=data['pool'];ns=sys.argv[3]
choices={'truth':2,'order':3,'option':2,**dict(data['declarations'])}
ops=dict(add='add',sub='sub',compare='compare',shl='shl',shr='shr',**{'and':'band','or':'bor','xor':'bxor','mul':'mul','divmod':'divmod'})
def quote(s):return json.dumps(s)
def val(k):
 x=pool[k]
 if type(x)==int:return f'(.nat {x})'
 if x[0]=='tuple':return '(.tuple ['+', '.join(val(y) for y in x[1])+'])'
 assert x[0]=='case' and choices[x[1]]==x[2]
 return '(.case ⟨'+quote(x[1])+','+str(x[2])+'⟩ '+str(x[3])+' '+val(x[4])+')'
def graph(n,s,env,seen):
 assert s not in seen;seen.add(s);r=D[n]['sites'][s];a='⟨'+quote(n)+','+quote(s)+'⟩';k=r[0]
 e=lambda z,en=env:graph(n,z,en,seen)
 if k=='local': x=f'loc {a} {env.index(r[1])}'
 elif k=='literal':x=f'lit {a} {val(r[1])}'
 elif k=='prim':x=f'prim {a} .{ops[r[1]]} {e(r[2][0])} {e(r[2][1])}'
 elif k=='call':x=f'call {a} {names.index(r[1])} ['+', '.join(e(t) for t in r[2])+']'
 elif k=='get':x=f'get {a} {e(r[1])} {e(r[2])}'
 elif k=='let':x=f'letIn {a} {e(r[1])} {e(r[2],[n+"."+s]+env)}'
 elif k=='case_of':
  assert r[2]=='order' and r[3][0][0]==1 and len(r[3])==1 and r[4]
  x=f'caseOf {a} {e(r[1])} ⟨"order",3⟩ [(1,{e(r[3][0][1],[n+"."+s+".b0"]+env)})] (some {e(r[4])})'
 else:raise ValueError(r)
 return '(.'+x+')'
def frame(n,s,env,seen):
 assert s not in seen;seen.add(s);r=D[n]['sites'][s];k=r[0]
 e=lambda z,en=env:frame(n,z,en,seen)
 if k=='local':return 'some '+env[r[1]]
 if k=='literal':return 'some '+val(r[1])
 if k=='prim':return f'({e(r[2][0])}).bind fun a{s} => ({e(r[2][1])}).bind fun b{s} => some (primEvent .{ops[r[1]]} a{s} b{s}).2'
 if k=='get':return f'({e(r[1])}).bind fun a{s} => ({e(r[2])}).bind fun b{s}=>some (getEvent a{s} b{s}).2'
 if k=='call':
  args='some []'
  for i,t in reversed(list(enumerate(r[2]))):args=f'({e(t)}).bind fun a{s}_{i}=>({args}).bind fun z{s}_{i}=>some (a{s}_{i}::z{s}_{i})'
  return f'({args}).bind (program.value {names.index(r[1])})'
 if k=='let':return f'({e(r[1])}).bind fun p{s}=>'+e(r[2],dict(env,**{n+'.'+s:'p'+s}))
 if k=='case_of':
  return f'({e(r[1])}).bind fun w{s}=>onOrder w{s} (fun p{s}=>{e(r[3][0][1],dict(env,**{n+"."+s+".b0":"p"+s}))}) ({e(r[4])})'
 raise ValueError(r)
out=['import Read596',f'namespace LoomE4.{ns}','set_option maxRecDepth 100000','set_option maxHeartbeats 20000000']
for n in names:
 d=D[n];seen=set()
 if 'rules' in d:
  rs=[]
  for r in d['rules']:
   pat=r['patterns'][0]
   if pat[0]=='var':patt='.var';env=[n+'.'+pat[1]]
   else:assert pat[0]=='con' and pat[1]=='order' and pat[3]==[];patt=f'(.con0 ⟨"order",3⟩ {pat[2]})';env=[]
   rs.append(f'⟨[{patt}],{graph(n,r["body"],env,seen)}⟩')
  out.append(f'def rules_{n}:List Rule := ['+','.join(rs)+']')
  out.append(f'def def_{n}:Def := ⟨"{n}",{len(d["parameters"])},.ruled rules_{n}⟩')
 else:
  b=graph(n,d['root'],[n+'.'+x for x in d['parameters']],seen)
  out.append(f'def body_{n}:Expr := {b}')
  out.append(f'def def_{n}:Def := ⟨"{n}",{len(d["parameters"])},.plain body_{n}⟩')
 assert seen==set(d['sites'])
out.append('def program:Program := ⟨[],['+','.join('def_'+n for n in names)+'],'+str(names.index(data['program']['entry']))+'⟩')
for i,n in enumerate(names):
 if 'rules' in D[n]:out.append(f'theorem val_{n} (vs:List Value):program.value {i} vs=(firstMatch rules_{n} vs).bind fun r=>ev program.value r.1 r.2 := value_ruled (d:=def_{n}) rfl rfl')
 else:out.append(f'theorem val_{n} (vs:List Value):program.value {i} vs=ev program.value vs body_{n} := value_plain (d:=def_{n}) rfl rfl')
out.append('def onOrder (w:Value) (a:Value→Option Value) (b:Option Value):Option Value := match w with | .case c j p => if c=⟨"order",3⟩ then if 1=j then a p else b else some .none | _=>some .none')
for i,n in enumerate(names):
 d=D[n]
 if 'rules' in d:continue
 seen=set();ps=['v'+str(j) for j in range(len(d['parameters']))];params=' '.join(ps)
 expr=frame(n,d['root'],dict(zip((n+'.'+x for x in d['parameters']),ps)),seen);assert seen==set(d['sites'])
 out.append(f'noncomputable def frame_{n} ({params}:Value):Option Value := {expr}')
 out.append(f'theorem sem_{n} ({params}:Value):program.value {i} ['+','.join(ps)+f']=frame_{n} {params} := by\n  rw [val_{n},body_{n},frame_{n}]\n  rfl')
out.append(f'end LoomE4.{ns}')
Path(sys.argv[2]).write_text('\n'.join(out)+'\n')
