"""Generate the positive natural-entry proof from actual AST incl. paid helper calls."""
from pathlib import Path
exec(Path(__file__).with_name('proofgen.py').read_text().split("print('import LoomE3.Rules")[0])
v0=V
def V(v):
 if isinstance(v,tuple) and v and v[0]=='rawtuple':return '(.tuple '+v[1]+')'
 if isinstance(v,tuple):
  if len(v)==4 and v[0]=='case':return f'(.case ⟨{q(v[1])},{choices[v[1]]}⟩ {v[2]} {V(v[3])})'
  return '(.tuple '+L(map(V,v))+')'
 return v0(v)
class PG(Gen):
 def expr(self,k,scope,vs):
  n=self.n; tag,*a=defs[n]['sites'][k];child=lambda x:self.expr(x,scope,vs)
  if tag=='call' and a[0] in ('eqtag','orderNat','isnat','mul'):
   triples=[child(f) for f in a[1]];argv=[x[0] for x in triples];p,t=self.obtains(triples)
   if a[0] in ('eqtag','orderNat'):
    assert len(argv)==1 and argv[0][0]=='case'
    v=int(argv[0][2]==1 or (a[0]=='orderNat' and argv[0][2]==2))
    price=plus(p,'callQuote.price','literalQuote.price')
    term=f'computes_call_ruled ({t}) rfl rfl rfl computes_lit'
   else:
    self.seq+=1;h='hhcall'+str(self.seq);c='price'+str(self.seq)
    if a[0]=='isnat':
     v=1;rule='isnatNat '+str(argv[0])
    else:
     assert len(argv)==2
     v=f'(({argv[0]})*({argv[1]}))';rule=f'multiply ({argv[0]}) ({argv[1]})'
    self.emit(f'obtain ⟨{c},{h}⟩ := {rule}')
    price=plus(p,'callQuote.price',c);term=f'computes_call ({t}) rfl rfl {h}'
  elif tag=='length':
   x,p,h=child(a[0]);v=f'{x[1]}.length' if x and x[0]=='rawtuple' else len(x)
   price=plus(p,f'(lengthEvent {V(x)}).1.price');term=f'computes_len {h}'
  else:return super().expr(k,scope,vs)
  self.seq+=1;h='hh'+str(self.seq)
  self.emit(f'have {h} : Computes shelf {L(map(V,vs))} {E(n,k,scope)} {V(v)} {price} := {term}')
  return v,price,h
 def passage(self,k,scope,vs,dst,target):
  n=self.n;tag,*a=defs[n]['sites'][k];child=lambda x:self.expr(x,scope,vs)
  if tag=='let':
   x,p,h=child(a[0]);v,r,j=self.passage(a[1],[n+'.'+k]+scope,[x]+vs,dst,target);price=plus(p,r);term=f'(passes_let {h}).trans {j}'
  elif tag=='case_of':
   x,p,h=child(a[0]);i,b=next((i,b) for i,(t,b) in enumerate(a[2]) if t==x[2]);v,r,j=self.passage(b,[f'{n}.{k}.b{i}']+scope,[x[3]]+vs,dst,target);price=plus(p,r);term=f'(passes_caseOf {h} rfl).trans {j}'
  elif tag=='call' and a[0]==dst:
   triples=[child(f) for f in a[1]];v=[x[0] for x in triples];p,t=self.obtains(triples);price=plus(p,'callQuote.price');term=f'passes_call ({t}) rfl rfl'
  else:raise ValueError((tag,k,a))
  self.seq+=1;h='hh'+str(self.seq)
  self.emit(f'have {h} : Passes shelf {L(map(V,vs))} {E(n,k,scope)} {L(map(V,v))} (root {target}) {price} := {term}')
  return v,price,h

print('import LoomE3.Programs.Loop\nimport Ladder\nopen LoomE3 Shelf10 Proof506\nset_option maxRecDepth 100000\nset_option maxHeartbeats 10000000\nnamespace Entry506')
print('theorem isnatNat (x : Nat) : ∃ price, Computes shelf [.nat x] (root isnatDef) (.nat 1) price := by\n  by_cases hx : x=0\n  ·')
for tags,header in [([1],''),([2],'  ·')]:
 if header:print(header)
 g=PG('isnat',tags)
 v,p,h=run(g,['x']);print(f'    exact ⟨_,{h}⟩')
print('#print axioms isnatNat')
print('theorem positiveEntry (d x y a0 : Nat) (rs : List Value) (ha0 : 0<a0) (hlo : a0*a0<d) (hhi : d<(a0+1)*(a0+1)) (hn : 0<rs.length) : ∃ price, Passes shelf [.tuple [.nat d,.nat x,.nat y,.nat 0,.nat a0,.tuple rs]] (root mainDef) [.nat d,.nat a0,.tuple rs,.nat rs.length,.nat 0,.nat 0,.nat 1,.nat a0,.nat 0,.nat 1,.nat 1,.nat 0,.nat 0,.nat 0,.nat x,.nat y] (root loopDef) price := by')
g=PG('main',[1,1,1,1,1,1,1,0,2,0,0,1,2],pad='  ')
v,p,h=g.passage(defs['main']['root'],['main.arg'],[('d','x','y','0','a0',('rawtuple','rs'))],'loop','loopDef');print('\n'.join(g.lines));print(f'  exact ⟨_,{h}⟩')
print('#print axioms positiveEntry\nend Entry506')
