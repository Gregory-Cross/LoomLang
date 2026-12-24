"""Exact JSON constructor graph plus direct semantic frames (no evaluator execution)."""
import sys,json
from pathlib import Path
p=json.loads(Path(sys.argv[1]).read_text());defs=p['program']['definitions'];names=list(defs);pool=p['pool'];choices={'truth':2,'order':3,'option':2,**dict(p['declarations'])}
ops={'add':'add','sub':'sub','compare':'compare','and':'band','or':'bor','xor':'bxor','shr':'shr','shl':'shl'}
quote=lambda x:json.dumps(x,ensure_ascii=True)
def val(ref,path=()):
 assert ref not in path
 x=pool[ref]
 if type(x)==int:return '(.nat '+str(x)+')'
 if x[0]=='tuple':return '(.tuple ['+', '.join(val(y,path+(ref,)) for y in x[1])+'])'
 assert x[0]=='case' and x[2]==choices[x[1]]
 return '(.case ⟨'+quote(x[1])+', '+str(x[2])+'⟩ '+str(x[3])+' '+val(x[4],path+(ref,))+')'
def tr(n,s,env,seen,frame=False):
 assert s not in seen;seen.add(s)
 x=defs[n]['sites'][s];k=x[0];at='⟨'+quote(n)+', '+quote(s)+'⟩'
 e=lambda z,en=env:tr(n,z,en,seen,frame)
 if frame:
  if k=='local':return 'some '+env[n+'.'+x[1].split('.',1)[1]]
  if k=='literal':return 'some '+val(x[1])
  if k in ('prim','get','length','case','tuple','call'):
   if k=='prim': args=x[2];out=f'some (primEvent .{ops[x[1]]} a{s}_0 a{s}_1).2'
   elif k=='get':args=x[1:];out=f'some (getEvent a{s}_0 a{s}_1).2'
   elif k=='length':args=[x[1]];out=f'some (lengthEvent a{s}_0).2'
   elif k=='case':args=[x[3]];out=f'some (.case ⟨"{x[1]}",{choices[x[1]]}⟩ {x[2]} a{s}_0)'
   elif k in ('tuple','call'):
    args=x[1] if k=='tuple' else x[2]
    vals='some []'
    for i in reversed(range(len(args))):
     vals=f'({e(args[i])}).bind fun a{s}_{i} => ({vals}).bind fun z{s}_{i} => some (a{s}_{i}::z{s}_{i})'
    return f'({vals}).bind '+(f'(program.value {names.index(x[1])})' if k=='call' else '(fun vs => some (.tuple vs))')
   for i in reversed(range(len(args))):out=f'({e(args[i])}).bind fun a{s}_{i} => {out}'
   return out
  if k=='let':return f'({e(x[1])}).bind fun p{s} => '+e(x[2],dict(env,**{n+'.'+s:'p'+s}))
  if k=='case_of':
   cs=x[2];assert cs=='order' and len(x[3])==1 and x[4] is not None
   a=e(x[1]);b=e(x[3][0][1],dict(env,**{n+'.'+s+'.b0':'p'+s}));z=e(x[4])
   return f'({a}).bind fun w{s} => onOrder {x[3][0][0]} w{s} (fun p{s} => {b}) ({z})'
  raise ValueError(x)
 if k=='local':body='loc '+at+' '+str(env.index(x[1]))
 elif k=='literal':body='lit '+at+' '+val(x[1])
 elif k=='prim':body='prim '+at+' .'+ops[x[1]]+' '+e(x[2][0])+' '+e(x[2][1])
 elif k=='call':body='call '+at+' '+str(names.index(x[1]))+' ['+', '.join(e(z) for z in x[2])+']'
 elif k=='length':body='len '+at+' '+e(x[1])
 elif k=='get':body='get '+at+' '+e(x[1])+' '+e(x[2])
 elif k=='tuple':body='tup '+at+' ['+', '.join(e(z) for z in x[1])+']'
 elif k=='case':body='cas '+at+' ⟨'+quote(x[1])+', '+str(choices[x[1]])+'⟩ '+str(x[2])+' '+e(x[3])
 elif k=='let':body='letIn '+at+' '+e(x[1])+' '+e(x[2],[n+'.'+s]+env)
 elif k=='case_of':
  cs=x[2]
  body='caseOf '+at+' '+e(x[1])+' ⟨'+quote(cs)+', '+str(choices[cs])+'⟩ ['+', '.join('('+str(j)+','+e(z,[n+'.'+s+'.b'+str(i)]+env)+')' for i,(j,z) in enumerate(x[3]))+'] '+('none' if x[4] is None else '(some '+e(x[4])+')')
 else:raise ValueError(k)
 return '(.'+body+')'
out=['import Read596','namespace LoomE4.RamseyGenerated','set_option maxRecDepth 100000','set_option maxHeartbeats 20000000']
for n in names:
 d=defs[n];seen=set()
 if 'rules' in d:
  rs=[]
  for r in d['rules']:
   pat=r['patterns'][0]
   if pat[0]=='var':patt='.var';env=[n+'.'+pat[1]]
   else:assert pat[0]=='con' and pat[1]=='order' and pat[3]==[];patt='(.con0 ⟨"order",3⟩ '+str(pat[2])+')';env=[]
   rs.append('⟨['+patt+'],'+tr(n,r['body'],env,seen)+'⟩')
  out.append(f'def rules_{n}:List Rule := ['+','.join(rs)+']')
  out.append(f'def def_{n}:Def := ⟨"{n}",{len(d["parameters"])},.ruled rules_{n}⟩')
 else:
  b=tr(n,d['root'],[n+'.'+x for x in d['parameters']],seen)
  out.append(f'def body_{n}: Expr := {b}')
  out.append(f'def def_{n}: Def := ⟨"{n}",{len(d["parameters"])},.plain body_{n}⟩')
 assert seen==set(d['sites'])
out.append('def program : Program := ⟨[⟨"ramsey",3⟩],['+','.join('def_'+n for n in names)+'],'+str(names.index(p['program']['entry']))+'⟩')
for j,n in enumerate(names):
 d=defs[n]
 if 'rules' in d:out.append(f'theorem val_{n} (vs:List Value): program.value {j} vs=(firstMatch rules_{n} vs).bind fun r=>ev program.value r.1 r.2 := value_ruled (d:=def_{n}) rfl rfl')
 else:out.append(f'theorem val_{n} (vs:List Value): program.value {j} vs=ev program.value vs body_{n} := value_plain (d:=def_{n}) rfl rfl')
out=['import RamseyProgram','namespace LoomE4.RamseyGenerated','set_option maxRecDepth 100000','set_option maxHeartbeats 20000000'];out.append('def onOrder (wanted:Nat) (w:Value) (a:Value→Option Value) (b:Option Value):Option Value := match w with | .case c j p => if c=⟨"order",3⟩ then if wanted=j then a p else b else b | _=>b')
# actual ev for wrong choice and noncase with else? check Meaning! It says some none not b for wrong choice.
out[-1]='def onOrder (wanted:Nat) (w:Value) (a:Value→Option Value) (b:Option Value):Option Value := match w with | .case c j p => if c=⟨"order",3⟩ then if wanted=j then a p else b else some .none | _=>some .none'
for j,n in enumerate(names):
 d=defs[n]
 if 'rules' in d:continue
 seen=set();pars=['v'+str(i) for i in range(len(d['parameters']))]
 expr=tr(n,d['root'],dict(zip((n+'.'+x for x in d['parameters']),pars)),seen,True);assert seen==set(d['sites'])
 args=' '.join(pars)
 out.append(f'noncomputable def frame_{n} ({args}:Value):Option Value := {expr}')
 out.append(f'theorem sem_{n} ({args}:Value):program.value {j} ['+','.join(pars)+f']=frame_{n} {args} := by\n  rw [{n}_value,body_{n},frame_{n}]\n  rfl')
out.append('end LoomE4.RamseyGenerated')
Path(sys.argv[2]).write_text('\n'.join(out)+'\n')
