"""Resolve mathematical checker graph into Lean E4 syntax only."""
import json,pathlib,sys
p=json.load(open(sys.argv[1]));defs=p['program']['definitions'];names=list(defs);pool=p['pool'];S=lambda x:json.dumps(x,ensure_ascii=False)
def val(k):
 a=pool[k]
 return f'(.nat {a})'if type(a)is int else '(.tuple ['+','.join(val(i)for i in a[1])+'])'
out=['import Shelf4.Meaning','namespace LoomE4.RupGraph660','set_option maxRecDepth 100000']
for name,d in defs.items():
 seen=set()
 def go(k,e):
  assert k not in seen;seen.add(k);a=d['sites'][k];t=f'⟨{S(name)},{S(k)}⟩';c=lambda z:go(z,e);tag=a[0]
  if tag=='local':return f'(.loc {t} {e.index(a[1])})'
  if tag=='literal':return f'(.lit {t} {val(a[1])})'
  if tag=='prim':return f'(.prim {t} .'+{'and':'band','or':'bor','xor':'bxor'}.get(a[1],a[1])+' '+c(a[2][0])+' '+c(a[2][1])+')'
  if tag=='call':return f'(.call {t} {names.index(a[1])} ['+','.join(c(z)for z in a[2])+'])'
  if tag=='get':return f'(.get {t} {c(a[1])} {c(a[2])})'
  if tag=='length':return f'(.len {t} {c(a[1])})'
  if tag=='tuple':return f'(.tup {t} ['+','.join(c(z)for z in a[1])+'])'
  if tag=='let':return f'(.letIn {t} {c(a[1])} {go(a[2],[name+"."+k]+e)})'
  if tag=='case_of':return f'(.caseOf {t} {c(a[1])} ⟨"order",3⟩ ['+','.join(f'({j},{go(b,[name+"."+k+".b"+str(i)]+e)})'for i,(j,b)in enumerate(a[3]))+'] (some '+c(a[4])+'))'
  raise ValueError(tag)
 b=go(d['root'],[name+'.'+a for a in d['parameters']]);assert seen==set(d['sites']);out.extend([f'def body_{name}:Expr := {b}',f'def def_{name}:Def := ⟨{S(name)},{len(d["parameters"])},.plain body_{name}⟩'])
out += ['def program:Program := ⟨[],['+','.join('def_'+x for x in names)+f'],{names.index(p["program"]["entry"])}⟩','end LoomE4.RupGraph660'];pathlib.Path(sys.argv[2]).write_text('\n'.join(out)+'\n')
