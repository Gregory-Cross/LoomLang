"""Translate the exact packed JSON program to E4 constructor graph, no evaluation."""
import json,sys
from pathlib import Path
p=json.loads(Path(sys.argv[1]).read_text())
defs=p['program']['definitions'];names=list(defs);pool=p['pool'];choices={'truth':2,'order':3,'option':2,**dict(p['declarations'])}
ops={'add':'add','sub':'sub','compare':'compare','and':'band','xor':'bxor','shr':'shr','shl':'shl'}
quote=lambda x:json.dumps(x,ensure_ascii=True)
def val(ref,path=()):
 assert ref not in path
 x=pool[ref]
 if type(x)==int:return '(.nat '+str(x)+')'
 if x[0]=='tuple':return '(.tuple ['+', '.join(val(y,path+(ref,)) for y in x[1])+'])'
 assert x[0]=='case' and x[2]==choices[x[1]]
 return '(.case ⟨'+quote(x[1])+', '+str(x[2])+'⟩ '+str(x[3])+' '+val(x[4],path+(ref,))+')'
def tr(n,s,env,seen):
 assert s not in seen;seen.add(s)
 x=defs[n]['sites'][s];k=x[0];at='⟨'+quote(n)+', '+quote(s)+'⟩'
 e=lambda s,en=env:tr(n,s,en,seen)
 if k=='local':body='loc '+at+' '+str(env.index(x[1]))
 elif k=='literal':body='lit '+at+' '+val(x[1])
 elif k=='prim':body='prim '+at+' .'+ops[x[1]]+' '+e(x[2][0])+' '+e(x[2][1])
 elif k=='call':body='call '+at+' '+str(names.index(x[1]))+' ['+', '.join(e(z) for z in x[2])+']'
 elif k=='length':body='len '+at+' '+e(x[1])
 elif k=='get':body='get '+at+' '+e(x[1])+' '+e(x[2])
 elif k=='let':body='letIn '+at+' '+e(x[1])+' '+e(x[2],[n+'.'+s]+env)
 elif k=='case_of':
  cs=x[2];assert x[4] is None and len(x[3])==choices[cs]
  body='caseOf '+at+' '+e(x[1])+' ⟨'+quote(cs)+', '+str(choices[cs])+'⟩ ['+', '.join('('+str(j)+','+e(z,[n+'.'+s+'.b'+str(i)]+env)+')' for i,(j,z) in enumerate(x[3]))+'] none'
 else:raise ValueError(k)
 return '(.'+body+')'
out=['import CodeGeneral','namespace LoomE4.Rows592','set_option maxRecDepth 100000','set_option maxHeartbeats 20000000']
for n in names:
 d=defs[n];seen=set();b=tr(n,d['root'],[n+'.'+x for x in d['parameters']],seen);assert seen==set(d['sites'])
 out.append(f'def body_{n}: Expr := {b}')
 out.append(f'def def_{n}: Def := ⟨{quote(n)},{len(d["parameters"])},.plain body_{n}⟩')
out.append('def program : Program := ⟨[⟨"linear",2⟩],['+','.join('def_'+n for n in names)+'],'+str(names.index(p['program']['entry']))+'⟩')
for j,n in enumerate(names):
 out.append(f'theorem {n}_value (vs:List Value) : program.value {j} vs=ev program.value vs body_{n} := value_plain (d:=def_{n}) rfl rfl')
out.append('end LoomE4.Rows592')
Path(sys.argv[2]).write_text('\n'.join(out)+'\n')
