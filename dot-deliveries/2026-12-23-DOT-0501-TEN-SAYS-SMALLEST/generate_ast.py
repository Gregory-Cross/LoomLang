"""Generate explicit resolved E3 definitions from sealed shelf 10 JSON."""
import json,sys
from pathlib import Path
j=json.loads(Path(sys.argv[1]).read_text())
defs=j['program']['definitions']; names=list(defs); pool=j['pool']; choices={'order':3,'option':2,'truth':2,**dict(j['declarations'])}
seen={}
def q(s):return json.dumps(s,ensure_ascii=False)
def cl(c):return f'⟨{q(c)}, {choices[c]}⟩'
def L(xs):return '['+', '.join(xs)+']'
def v(k):
 a=pool[k]
 if type(a)==int:return f'(.nat {a})'
 assert a==['tuple',[]]
 return '.empty'
def e(n,k,scope):
 node=defs[n]['sites'][k]; tag,*a=node
 seen.setdefault(n,set()).add(k)
 st=f'⟨{q(n)}, {q(k)}⟩'
 child=lambda x:e(n,x,scope)
 if tag=='local':
  assert scope.count(a[0])==1
  return f'(.loc {st} {scope.index(a[0])})'
 if tag=='literal': return f'(.lit {st} {v(a[0])})'
 if tag=='let':return f'(.letIn {st} {child(a[0])} {e(n,a[1],[n+"."+k]+scope)})'
 if tag=='call':return f'(.call {st} {names.index(a[0])} {L(map(child,a[1]))})'
 if tag=='tuple':return f'(.tup {st} {L(map(child,a[0]))})'
 if tag=='case':return f'(.cas {st} {cl(a[0])} {a[1]} {child(a[2])})'
 if tag=='case_of':
  arms=L(f'({num}, {e(n,b,[n+"."+k+".b"+str(i)]+scope)})' for i,(num,b) in enumerate(a[2]))
  els='none' if a[3] is None else f'(some {child(a[3])})'
  return f'(.caseOf {st} {child(a[0])} {cl(a[1])} {arms} {els})'
 if tag=='prim':return f'(.prim {st} .{a[0]} {child(a[1][0])} {child(a[1][1])})'
 if tag=='length':return f'(.len {st} {child(a[0])})'
 if tag=='get':return f'(.get {st} {child(a[0])} {child(a[1])})'
 raise ValueError(node)
def pat(p):
 if p[0]=='var':return '.var',[p[1]]
 assert p[0]=='con' and not p[3]
 return f'(.con0 {cl(p[1])} {p[2]})',[]
print('import LoomE3.Program\nopen LoomE3\nnamespace Shelf10\nset_option maxRecDepth 10000\nset_option maxHeartbeats 4000000')
for n,d in defs.items():
 if 'root' in d:
  b=f'(.plain {e(n,d["root"],[n+"."+p for p in d["parameters"]])})'
 else:
  rs=[]
  for i,r in enumerate(d['rules']):
   ps,xs=zip(*(pat(p) for p in r['patterns']))
   scope=[n+'.r'+str(i)+'.'+x for group in xs for x in group]
   rs.append(f'⟨{L(ps)}, {e(n,r["body"],scope)}⟩')
  b=f'(.ruled {L(rs)})'
 assert seen[n]==set(d['sites'])
 print(f'def {n}Def : Def := ⟨{q(n)}, {len(d["parameters"])}, {b}⟩')
print(f'def shelf : Program := ⟨{L(cl(c) for c,_ in j["declarations"])}, {L(n+"Def" for n in names)}, {names.index(j["program"]["entry"])}⟩')
print('end Shelf10')
