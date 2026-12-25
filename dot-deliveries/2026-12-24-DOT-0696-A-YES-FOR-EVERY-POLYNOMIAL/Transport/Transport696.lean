import Graph692Candidate
import PolyGraph682
namespace LoomE4.Transport696

mutual
def exprOK (N:Nat):Expr→Bool
 | .loc .. => true
 | .lit .. => true
 | .letIn _ a b => exprOK N a && exprOK N b
 | .call _ f es => decide (f<N) && exprsOK N es
 | .tup _ es => exprsOK N es
 | .cas _ _ _ e => exprOK N e
 | .caseOf _ e _ arms els => exprOK N e && armsOK N arms && elseOK N els
 | .prim _ _ a b => exprOK N a && exprOK N b
 | .len _ t => exprOK N t
 | .get _ t i => exprOK N t && exprOK N i
def exprsOK (N:Nat):List Expr→Bool
 | [] => true
 | e::es => exprOK N e && exprsOK N es
def armsOK (N:Nat):List (Nat×Expr)→Bool
 | [] => true
 | (_,e)::rest => exprOK N e && armsOK N rest
def elseOK (N:Nat):Option Expr→Bool
 | none=>true
 | some e=>exprOK N e
end

def opOK (N:Nat):Op→Bool
 | .call f=>decide (f<N)
 | _=>true
def controlOK (N:Nat):Control→Bool
 | .enter _=>false
 | .eval _ e=>exprOK N e
 | .obtain _ _ op _ es=>opOK N op && exprsOK N es
 | .transfer f _=>decide (f<N)
 | .ret _=>true

def defOK (N:Nat)(d:Def):Bool:=
 match d.body with
 | .plain e=>exprOK N e
 | .ruled _=>false
def prefixOK (P:Program)(N:Nat):Prop:=(P.defs.take N).all (defOK N)=true

theorem findArmOK {N j:Nat}{as:List (Nat×Expr)}{e:Expr}(h:armsOK N as=true)(he:findArm j as=some e):
 exprOK N e=true:=by
 induction as with
 | nil=>simp [findArm] at he
 | cons a as ih=>
   obtain ⟨i,b⟩:=a
   simp only [armsOK,Bool.and_eq_true] at h
   simp only [findArm] at he
   split at he
   · cases he;exact h.1
   · exact ih h.2 he

theorem analyseOK {N:Nat}{env:List Value}{c:Choice}{arms:List (Nat×Expr)}{els:Option Expr}{w:Value}{next:Control}
 (ha:armsOK N arms=true)(he:elseOK N els=true)(h:analyse env c arms els w=some next):controlOK N next=true:=by
 cases w with
 | nat n=>simp [analyse] at h;subst next;rfl
 | tuple xs=>simp [analyse] at h;subst next;rfl
 | case c' j v=>
   simp only [analyse] at h
   split at h
   · split at h
     · rename_i e hfind
       cases h
       exact findArmOK ha hfind
     · rename_i e hfind hels
       cases h
       simpa [hels,elseOK,controlOK] using he
     · contradiction
   · cases h;rfl

theorem eventOK {N:Nat}{op:Op}{vs:List Value}{q:Quote}{c:Control}
 (h:opOK N op=true)(he:op.event vs=some (q,c)):controlOK N c=true:=by
 cases op with
 | call f=>simp [Op.event,Op.priced] at he;obtain ⟨_,rfl⟩:=he;exact h
 | tup=>simp [Op.event,Op.priced] at he;obtain ⟨_,rfl⟩:=he;rfl
 | cas c j=>
   simp only [Op.event,Op.priced] at he
   split at he <;> simp_all [controlOK] <;> (obtain ⟨_,rfl⟩:=he;rfl)
 | prim op=>
   simp only [Op.event,Op.priced] at he
   split at he <;> simp_all [controlOK] <;> (obtain ⟨_,rfl⟩:=he;rfl)
 | len=>
   simp only [Op.event,Op.priced] at he
   split at he <;> simp_all [controlOK] <;> (obtain ⟨_,rfl⟩:=he;rfl)
 | get=>
   simp only [Op.event,Op.priced] at he
   split at he <;> simp_all [controlOK] <;> (obtain ⟨_,rfl⟩:=he;rfl)

theorem prefix_defOK {P:Program}{N f:Nat}{d:Def}(hp:prefixOK P N)(hf:f<N)(hd:P.defs[f]?=some d):
 defOK N d=true:=by
 have htake:(P.defs.take N)[f]?=some d:=by rwa [List.getElem?_take_of_lt hf]
 have hmem:=List.mem_of_getElem? htake
 exact List.all_eq_true.mp hp d hmem

theorem prefix_get {P Q:Program}{N f:Nat}(hs:P.defs.take N=Q.defs.take N)(hf:f<N):
 P.defs[f]?=Q.defs[f]? :=by
 rw [←List.getElem?_take_of_lt hf,hs,List.getElem?_take_of_lt hf]

theorem gives_transport {P Q:Program}{N:Nat}(hs:P.defs.take N=Q.defs.take N)(hp:prefixOK P N)
 {c:Control}{v:Value}(hg:Gives P c v)(hc:controlOK N c=true):
 Gives Q c v:=by
 induction hg with
 | ret=>exact .ret
 | enter h ih=>simp [controlOK] at hc
 | loc h=>exact .loc h
 | lit=>exact .lit
 | letIn ha hb iha ihb=>
   simp only [controlOK,exprOK,Bool.and_eq_true] at hc
   exact .letIn (iha hc.1) (ihb hc.2)
 | call h ih=>
   simp only [controlOK,exprOK] at hc
   exact .call (ih hc)
 | tup h ih=>
   exact .tup (ih (by simpa [controlOK,exprOK,opOK] using hc))
 | cas h ih=>
   exact .cas (ih (by simpa [controlOK,exprOK,exprsOK,opOK] using hc))
 | prim h ih=>
   exact .prim (ih (by simpa [controlOK,exprOK,exprsOK,opOK] using hc))
 | len h ih=>
   exact .len (ih (by simpa [controlOK,exprOK,exprsOK,opOK] using hc))
 | get h ih=>
   exact .get (ih (by simpa [controlOK,exprOK,exprsOK,opOK] using hc))
 | caseOf h ha h' ih ih'=>
   simp only [controlOK,exprOK,Bool.and_eq_true] at hc
   exact .caseOf (ih hc.1.1) ha (ih' (analyseOK hc.1.2 hc.2 ha))
 | child h h' ih ih'=>
   simp only [controlOK,exprsOK,Bool.and_eq_true] at hc
   exact .child (ih hc.2.1) (ih' (by simp [controlOK,hc.1,hc.2.2]))
 | event he h ih=>
   simp only [controlOK,exprsOK,Bool.and_true] at hc
   exact .event he (ih (eventOK hc he))
 | plain hd hb h ih=>
   simp only [controlOK,decide_eq_true_eq] at hc
   have hd':=prefix_defOK hp hc hd
   simp [defOK,hb] at hd'
   exact .plain ((prefix_get hs hc).symm.trans hd) hb (ih hd')
 | ruled hd hb hm h ih=>
   simp only [controlOK,decide_eq_true_eq] at hc
   have hd':=prefix_defOK hp hc hd
   simp [defOK,hb] at hd'

theorem gives_both {P Q:Program}{N:Nat}(hs:P.defs.take N=Q.defs.take N)(hp:prefixOK P N)
 {c:Control}{v:Value}(hc:controlOK N c=true):Gives P c v↔Gives Q c v:=by
 have hq:prefixOK Q N:=by unfold prefixOK at *;simpa [←hs] using hp
 exact ⟨fun h=>gives_transport hs hp h hc,fun h=>gives_transport hs.symm hq h hc⟩

theorem prefix_values {P Q:Program}{N f:Nat}(hs:P.defs.take N=Q.defs.take N)(hp:prefixOK P N)
 (hf:f<N)(vs:List Value):P.value f vs=Q.value f vs:=by
 have hb (v:Value):P.value f vs=some v↔Q.value f vs=some v:=by
   rw [value_iff,value_iff]
   exact gives_both hs hp (by simp [controlOK,hf])
 cases hP:P.value f vs with
 | none=>
   cases hQ:Q.value f vs with
   | none=>rfl
   | some v=>have h:=(hb v).2 hQ;rw [hP] at h;contradiction
 | some v=>exact ((hb v).1 hP).symm

theorem same_helpers : Poly682.program.defs.take 17=Poly692Candidate.program.defs.take 17:=rfl
theorem closed_helpers : prefixOK Poly682.program 17:=by rfl
theorem helpers_value (f:Nat)(h:f<17)(vs:List Value):
 Poly692Candidate.program.value f vs=Poly682.program.value f vs:=
 (prefix_values same_helpers closed_helpers h vs).symm

#print axioms gives_transport
#print axioms prefix_values
#print axioms same_helpers
#print axioms closed_helpers
#print axioms helpers_value
end LoomE4.Transport696
