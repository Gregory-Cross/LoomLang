"""Transform 0648 checked one-step lemmas to explicit callback step and indexed finite certificates."""
import pathlib,sys,re,hashlib,json
q=pathlib.Path(sys.argv[1]);w=pathlib.Path(sys.argv[2]);prior=next((q/'inputs/dot-deliveries').glob('*0648*'))
manifest=json.loads((prior/'OUTPUT_BINDINGS.json').read_text());entries={r['path']:r for r in manifest['files']}
out=w/'src/reference/lean/E4'
def read(name):
 p=prior/'proofs'/name; b=p.read_bytes(); row=entries['proofs/'+name];assert hashlib.sha256(b).hexdigest()==row['sha256'] and len(b)==row['bytes'];return b.decode()
def save(name,s): (out/name).write_text(s)
# Same exact unconditional indexed name lookup lemmas: no partial definitions used.
save('Lookup652.lean',read('Lookup4.lean').replace('Document648','Document652'))
s=read('Step4.lean').replace('import Lookup4','import Lookup652').replace('Document648','Document652')
# Use actual public totalized source's factored step; do not duplicate it.
a=s.index('def exprStep');b=s.index('@[simp] theorem okBind',a)
s=s[:a]+s[b:]
# Replace one-step theorem's function equation by a supplied callback; theorem about *actual exprStep*.
a=s.index('def seenAt'); b=s.index('theorem plain_root',a)
middle=s[a:b].replace('(eqn : ExprEquation)','(go : Ctx → DefDoc → List String → J → M Expr)').replace('(eqn:ExprEquation)','(go : Ctx → DefDoc → List String → J → M Expr)')
middle=middle.replace('  rw [eqn]\n','')
# Every theorem conclusion that calls expr on literal written site o becomes actual exprStep.
middle=middle.replace('(Decode.expr cx d scope (.str o)).run st','(Decode.exprStep go cx d scope (.str o)).run st')
middle=middle.replace('Decode.expr cx d','go cx d')
middle=middle.replace('local_step eqn','local_step go')
s=s[:a]+middle+s[b:]
save('Step652.lean',s)
# Indexed finite certificate of the same node/state/scope tree. The fuel
# index is a height allowance: children get exactly one less, not divided budget.
s=read('Tree4.lean').replace('import Step4','import Step652').replace('Document648','Document652')
# Every Tree/Forest family gains a fuel index immediately after its parameters.
s=s.replace(': List String → St → J → Expr → St → Prop where',': Nat → List String → St → J → Expr → St → Prop where')
s=s.replace(': List String → St → List J → List Expr → St → Prop where',': Nat → List String → St → List J → List Expr → St → Prop where')
# edit constructors only, then generate recursor proof. 
a=s.index('mutual\ninductive Tree');b=s.index('end\ntheorem Tree.sound',a)
block=s[a:b]
# recursive premises get smaller fuel; result index gets fuel+1.
block=block.replace('Tree cx d ', 'Tree cx d fuel ').replace('Forest cx d ','Forest cx d fuel ')
block=block.replace('Tree cx d fuel scope st (.str o)','Tree cx d (fuel+1) scope st (.str o)')
s=s[:a]+block+s[b:]
# Recursor proof from 0648, solved against actual exprFuel's definitional equation.
a=s.index('theorem Tree.sound');b=s.index('theorem plain_document_tree',a)
t=''
for typ in ('Tree','Forest'):
 args=('j e' if typ=='Tree' else 'js es')
 rhs='(Decode.exprFuel fuel cx d scope j).run st=.ok (e,sf)' if typ=='Tree' else '(js.mapM (Decode.exprFuel fuel cx d scope)).run st=.ok (es,sf)'
 t+=f'''theorem {typ}.sound {{cx d fuel scope st {args} sf}} (h:{typ} cx d fuel scope st {args} sf) : {rhs} := by
  refine {typ}.rec (motive_1:=fun fuel scope st j e sf _ => (Decode.exprFuel fuel cx d scope j).run st=.ok (e,sf))
    (motive_2:=fun fuel scope st js es sf _ => (js.mapM (Decode.exprFuel fuel cx d scope)).run st=.ok (es,sf))
    ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ h
  · intros; apply local_step <;> assumption
  · intros; apply literal_step <;> assumption
  · intros; apply let_step <;> assumption
  · intros; apply call_step <;> assumption
  · intros; apply tuple_step <;> assumption
  · intros; apply case_step <;> assumption
  · intros; apply length_step <;> assumption
  · intros; apply get_step <;> assumption
  · intros; apply prim_step <;> try assumption
    simp_all
  · intros; apply prim_step <;> try assumption
    simp_all
  · intros; rfl
  · intros; simp_all [List.mapM_cons]
'''
s=s[:a]+t+s[b:]
s=s.replace('(eqn:ExprEquation)(hr:', '(hr:').replace('cert:Tree cx d (d.params.map','cert:Tree cx d (d.sites.length+2) (d.params.map')
s=s.replace('(cert.sound eqn)','(cert.sound)')
# Definitionally equal wrapper, no premise.
s=s.replace('plain_root cx d r e st sf hr (cert.sound) allSeen','plain_root cx d r e st sf hr cert.sound allSeen')
save('Tree652.lean',s)
# pattern step now actual source, index fuel, no opaque recursion hypothesis.
s=read('Patterns648_4.lean').replace('import Step4','import Step652').replace('Document648','Document652')
a=s.index('def patternStep');b=s.index('inductive PatternTree',a);s=s[:a]+s[b:]
s=s.replace(' : St→J→Pattern→List String→St→Prop',' : Nat→St→J→Pattern→List String→St→Prop').replace('PatternTree cx ', 'PatternTree cx fuel ')
for text in ['PatternTree cx fuel st (.arr']:
 s=s.replace(text,'PatternTree cx (fuel+1) st (.arr')
s=s.replace('theorem PatternTree.sound (eqn:PatternEquation) (h:PatternTree cx fuel st p q xs sf)', 'theorem PatternTree.sound (h:PatternTree cx fuel st p q xs sf)')
s=s.replace('(Decode.pattern cx p).run st','(Decode.patternFuel fuel cx p).run st')
s=s.replace('rw [eqn]; simp [patternStep','simp [Decode.patternFuel,Decode.patternStep').replace('rw [eqn];simp [patternStep','simp [Decode.patternFuel,Decode.patternStep')
s=s.replace(' : St→List J→List (Pattern×List String)→St→Prop',' : Nat→St→List J→List (Pattern×List String)→St→Prop').replace('PatternForest cx ','PatternForest cx fuel ')
s=s.replace('theorem PatternForest.sound (eqn:PatternEquation)(h:', 'theorem PatternForest.sound (h:')
s=s.replace('(ps.mapM (Decode.pattern cx)).run st','(ps.mapM (Decode.patternFuel fuel cx)).run st')
s=s.replace('h.sound eqn','h.sound')
save('Pattern652.lean',s)
