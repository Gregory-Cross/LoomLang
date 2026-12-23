"""Generate proof script from sealed AST with explicit cases, per-event exact quotes."""
import json,sys
from pathlib import Path
bound=Path(sys.argv[1]); data=json.loads(bound.read_text())
defs=data['program']['definitions']; names=list(defs); pool=data['pool']; choices={'order':3,'truth':2,'option':2,**dict(data['declarations'])}
def q(s):return json.dumps(s)
def L(xs):return '['+', '.join(xs)+']'
def E(n,k,scope):
 tag,*a=defs[n]['sites'][k]; st=f'⟨{q(n)},{q(k)}⟩'; child=lambda x:E(n,x,scope)
 if tag=='local':return f'(.loc {st} {scope.index(a[0])})'
 if tag=='literal':return f'(.lit {st} {V(pool[a[0]] if type(pool[a[0]])==int else ())})'
 if tag=='let':return f'(.letIn {st} {child(a[0])} {E(n,a[1],[n+"."+k]+scope)})'
 if tag=='call':return f'(.call {st} {names.index(a[0])} {L(map(child,a[1]))})'
 if tag=='tuple':return f'(.tup {st} {L(map(child,a[0]))})'
 if tag=='case':return f'(.cas {st} ⟨{q(a[0])},{choices[a[0]]}⟩ {a[1]} {child(a[2])})'
 if tag=='case_of':return f'(.caseOf {st} {child(a[0])} ⟨{q(a[1])},{choices[a[1]]}⟩ {L(f"({num}, {E(n,b,[n+'.'+k+'.b'+str(i)]+scope)})" for i,(num,b) in enumerate(a[2]))} '+('none' if a[3] is None else f'(some {child(a[3])})')+')'
 if tag=='prim':return f'(.prim {st} .{a[0]} {child(a[1][0])} {child(a[1][1])})'
 if tag=='get':return f'(.get {st} {child(a[0])} {child(a[1])})'
 if tag=='length':return f'(.len {st} {child(a[0])})'
 raise ValueError(tag)
def V(v):
 if isinstance(v,tuple):
  if len(v)==4 and v[0]=='case':return f'(.case ⟨{q(v[1])},{choices[v[1]]}⟩ {v[2]} {V(v[3])})'
  return '(.tuple '+L(map(V,v))+')'
 return f'(.nat ({v}))'
def plus(*xs):return '('+' + '.join(xs)+')'
class Gen:
 def __init__(self,n, tags, rec=None, pad='    '):
  self.n=n; self.tags=iter(tags); self.rec=rec; self.lines=[]; self.seq=0; self.pad=pad
 def emit(self,s):self.lines.append(self.pad+s)
 def expr(self,k,scope,vs):
  n=self.n;tag,*a=defs[n]['sites'][k];child=lambda x:self.expr(x,scope,vs); price=None
  if tag=='local':v=vs[scope.index(a[0])];price='localQuote.price';term='computes_loc rfl'
  elif tag=='literal':v=pool[a[0]];v=v if type(v)==int else ();price='literalQuote.price';term='computes_lit'
  elif tag=='let':
   x,p,h=child(a[0]);v,r,j=self.expr(a[1],[n+'.'+k]+scope,[x]+vs);price=plus(p,r);term=f'computes_let {h} {j}'
  elif tag=='prim':
   x,p,h=child(a[1][0]);y,r,j=child(a[1][1]);op=a[0];price=plus(p,r,f'({op}Quote ({x}) ({y})).price')
   if op=='compare':
    t=next(self.tags);v=('case','order',t,()); cond={0:f'{x} < {y}',1:f'{x} = {y}',2:f'{y} < {x}'}[t]
    term=f'by\n{self.pad}  have hh : {cond} := by omega\n{self.pad}  have hc := computes_compare (s := ⟨{q(n)},{q(k)}⟩) {h} {j}\n{self.pad}  simpa only [orderOf, order, Value.empty, if_true, if_false, '+({0:'if_pos hh',1:'if_neg (show ¬ ('+str(x)+' < '+str(y)+') from by omega), if_pos hh',2:'if_neg (show ¬ ('+str(x)+' < '+str(y)+') from by omega), if_neg (show ¬ ('+str(x)+' = '+str(y)+') from by omega)'}[t])+'] using hc'
   else:
    v=f'(({x}) {"+" if op=="add" else "-"} ({y}))';term=f'computes_{op} {h} {j}'
  elif tag=='case':
   x,p,h=child(a[2]);v=('case',a[0],a[1],x);price=plus(p,f'(caseQuote {V(x)}).price');term=f'computes_cas {h}'
  elif tag=='case_of':
   x,p,h=child(a[0]);i,b=next((i,b) for i,(t,b) in enumerate(a[2]) if t==x[2]);v,r,j=self.expr(b,[f'{n}.{k}.b{i}']+scope,[x[3]]+vs);price=plus(p,r);term=f'computes_caseOf {h} rfl {j}'
  elif tag=='tuple':
   triples=[child(f) for f in a[0]];v=tuple(x[0] for x in triples);p,term0=self.obtains(triples);price=plus(p,f'(tupleQuote ({L(map(V,v))})).price');term=f'computes_tup ({term0})'
  elif tag=='get':
   x,p,h=child(a[0]);i,r,j=child(a[1]);v=x[int(i)];price=plus(p,r,f'Quote.price (.known .getInside (2 + bits {i}) 0)');term=f'computes_get_inside {h} {j} rfl'
  elif tag=='call':
   triples=[child(f) for f in a[1]];argv=[x[0] for x in triples];p,term0=self.obtains(triples)
   assert a[0]=='ladder' and self.rec
   v,rcost,h=self.rec;price=plus(p,'callQuote.price',rcost);term=f'computes_call ({term0}) rfl rfl {h}'
  else:raise ValueError(tag)
  self.seq+=1;h='hh'+str(self.seq)
  self.emit(f'have {h} : Computes shelf {L(map(V,vs))} {E(n,k,scope)} {V(v)} {price} := {term}')
  return v,price,h
 def obtains(self,triples):
  if len(triples)==1:return triples[0][1],f'obtains_one {triples[0][2]}'
  p,t=self.obtains(triples[1:]);return plus(triples[0][1],p),f'obtains_cons {triples[0][2]} ({t})'
def run(g,args):
 v,p,h=g.expr(defs[g.n]['root'],[g.n+'.'+a for a in defs[g.n]['parameters']],args);print('\n'.join(g.lines));return v,p,h
print('import LoomE3.Rules\nimport Shelf10\nopen LoomE3 Shelf10\nset_option maxRecDepth 100000\nset_option maxHeartbeats 10000000\nnamespace Proof506')
print('def root (d : Def) : Expr := match d.body with | .plain e => e | .ruled _ => .lit ⟨"",""⟩ .empty')
print('theorem ladder (n s b : Nat) (hs : 0<s) : ∃ c r p, Computes shelf [.nat n,.nat s,.nat (b*s)] (root ladderDef) (.tuple [.nat c,.nat r]) p ∧ c+b*r=b*n ∧ r<s := by')
print('  by_cases hgt : n<s\n  ·')
v,p,h=run(Gen('ladder',[2]),['n','s','b*s'])
print(f'    exact ⟨0,n,_,{h},by simp, hgt⟩')
print('  · have hle : s≤n := by omega\n    obtain ⟨c,r,p,hrec,hinv,hr⟩ := ladder n (s+s) b (by omega)\n    rw [Nat.mul_add] at hrec\n    by_cases hlt : s<n\n    · by_cases hlt2 : s<r\n      ·')
for outer,inner,pad in [(0,0,'        '),(0,1,'          '),(0,2,'          '),(1,0,'        '),(1,1,'          '),(1,2,'          ')]:
 if outer==0 and inner==1: print('      · by_cases heq2 : s=r\n        ·')
 if outer==0 and inner==2: print('        ·')
 if outer==1 and inner==0: print('    · have heq : s=n := by omega\n      by_cases hlt2 : s<r\n      ·')
 if outer==1 and inner==1: print('      · by_cases heq2 : s=r\n        ·')
 if outer==1 and inner==2: print('        ·')
 v,p,h=run(Gen('ladder',[outer,inner],(('c','r'),'p','hrec'),pad),['n','s','b*s'])
 if inner==2:print(f'{pad}exact ⟨c,r,_,{h},hinv,by omega⟩')
 else:
  print(f'{pad}refine ⟨c+b*s,r-s,_,{h},?_,by omega⟩\n{pad}have hsum : (r-s)+s=r := Nat.sub_add_cancel (by omega)\n{pad}have hmul := congrArg (fun t => b*t) hsum\n{pad}simp only [Nat.mul_add] at hmul\n{pad}omega')
print('termination_by n+1-s\ndecreasing_by omega')

print('#print axioms ladder')
print('theorem multiply (x y : Nat) : ∃ p, Computes shelf [.nat x,.nat y] (root mulDef) (.nat (x*y)) p := by')
print('  by_cases hx : x=0\n  ·')
v,p,h=run(Gen('mul',[1]),['x','y'])
print(f'    exact ⟨_,by simpa [hx,root,mulDef] using {h}⟩')
print('  · by_cases hy : y=0\n    ·')
v,p,h=run(Gen('mul',[2,1],pad='      '),['x','y'])
print(f'      exact ⟨_,by simpa [hy,root,mulDef] using {h}⟩')
print('    · by_cases hxy : x<y\n      ·')
for i,pad,t1,t2 in [(0,'        ','x','y'),(1,'          ','y','x'),(2,'          ','y','x')]:
 if i==1:print('      · by_cases hxy2 : y=x\n        ·')
 if i==2:print('        ·')
 print(f'{pad}obtain ⟨c,r,p,hrec,hinv,hr⟩ := ladder {t1} 1 {t2} (by decide)\n{pad}have hr0 : r=0 := by omega\n{pad}subst r\n{pad}rw [Nat.mul_one] at hrec\n{pad}have hcprod : c=x*y := by simpa [Nat.mul_comm] using hinv')
 v,p,h=run(Gen('mul',[2,2,i],(('c','0'),'p','hrec'),pad),['x','y'])
 print(f'{pad}exact ⟨_,hcprod ▸ {h}⟩')

print('#print axioms multiply')
print('theorem pairPositive (x y p q : Nat) : ∃ price, Computes shelf [.nat x,.nat y,.nat p,.nat q,.nat 0] (root pairDef) (if x=p ∧ y=q then .case ⟨"pell",3⟩ 0 .empty else .case truth 0 .empty) price := by')
print('  by_cases hxp : x<p\n  ·')
for tags,pad,header in [([0],'    ',''),([1,0],'        ','  · by_cases hxe : x=p\n    · by_cases hyq : y<q\n      ·'),([1,1,1],'          ','      · by_cases hye : y=q\n        ·'),([1,2],'          ','        ·'),([2],'      ','    ·')]:
 if header:print(header)
 v,p,h=run(Gen('pair',tags,pad=pad),['x','y','p','q','0'])
 if tags==[1,1,1]:print(f'{pad}exact ⟨_,by rw [if_pos ⟨hxe,hye⟩]; exact {h}⟩')
 else:print(f'{pad}exact ⟨_,by rw [if_neg (by omega : ¬(x=p ∧ y=q))]; exact {h}⟩')
print('#print axioms pairPositive\nend Proof506')


