import RowsInv
namespace LoomE3.ShelfPrime
open LoomE3.Invert

inductive PrimeFacts (n:Nat) (cert:Value) : Prop where
  | leaf : n=2 → cert=.case ⟨"pcert",2⟩ 0 .empty → PrimeFacts n cert
  | node {g:Nat} {fs:List Value} {payload:Value}
      (hn:2<n) (hg1:1<g) (hg:g<n) (hfs:0<fs.length)
      (hcert:cert=.case ⟨"pcert",2⟩ 1 (.tuple [.nat g,.tuple fs]))
      (hrows:Eval program (REnv n (n-1) g fs 0 1 1 fs.length) rowsBody (.case truth 1 payload))
      (last:g^(n-1)%n=1) : PrimeFacts n cert

theorem primeFact (n:Nat) (cert outPayload:Value)
    (h:Eval program [.nat n,cert] primeBody (.case truth 1 outPayload)) : PrimeFacts n cert := by
  have hf := truthTagNotFalse outPayload
  have hn0 := truthTagNotNone outPayload
  obtain ⟨_,h⟩ := cmpGuardKnown (b0:=false) (b1:=true) (b2:=true) h hf hn0 (.loc rfl) .lit
  obtain ⟨hflag,h⟩ := cmpGuardKnown (b0:=false) (b1:=false) (b2:=true) h hf hn0 (.loc rfl) .lit
  have hn1 : 1<n := flagGT hflag
  obtain ⟨j,payload,body,hc,he,h⟩ := choiceInv h hn0
  have hc' := knownLoc hc rfl
  subst cert
  cases j with
  | zero =>
    simp [findArm] at he
    subst body
    obtain ⟨hflag,h⟩ := cmpGuardKnown (b0:=false) (b1:=true) (b2:=false) h hf hn0 (.loc rfl) .lit
    have hn2 : n=2 := flagEQ hflag
    obtain ⟨x,y,e,hx,hy,he,h⟩ := compareCaseInv h hn0
    obtain ⟨xs,hxs,hxl⟩ := lengthNatural hx
    have heq := knownLoc hxs rfl
    subst payload
    have hy' := litInv hy
    simp at hy'
    subst y
    by_cases hlt : x<0
    · omega
    · by_cases h0 : x=0
      · have hnil : xs=[] := List.length_eq_zero_iff.mp (by omega)
        subst xs
        exact .leaf hn2 rfl
      · simp [kOrder,hlt,h0,findArm] at he
        subst e
        exact False.elim (hf (litInv h))
  | succ j =>
    cases j with
    | zero =>
      simp [findArm] at he
      subst body
      obtain ⟨hflag,h⟩ := cmpGuardKnown (b0:=false) (b1:=false) (b2:=true) h hf hn0 (.loc rfl) .lit
      have hn2 : 2<n := flagGT hflag
      obtain ⟨l,z,hl,hz,hflag,h⟩ := cmpGuardInv (b0:=false) (b1:=true) (b2:=false) h hf hn0
      obtain ⟨xs,hxs,hxl⟩ := lengthNatural hl
      have he := knownLoc hxs rfl
      subst payload
      have hz' := litInv hz
      simp at hz'
      subst z
      have hxl2 : xs.length=2 := by have he := flagEQ hflag; omega
      rcases xs with _ | ⟨gv,xs⟩
      · simp at hxl2
      rcases xs with _ | ⟨fsv,xs⟩
      · simp at hxl2
      have hnil : xs.length=0 := by change xs.length+1+1=2 at hxl2; omega
      have hnil := List.length_eq_zero_iff.mp hnil
      subst xs
      obtain ⟨g0,hget,h⟩ := letInv h
      have hg0 := knownGet hget rfl rfl
      subst g0
      obtain ⟨fs0,hget,h⟩ := letInv h
      have hfs0 := knownGet hget rfl rfl
      subst fs0
      obtain ⟨g,z,hg,hz,hflag,h⟩ := cmpGuardInv (b0:=false) (b1:=true) (b2:=true) h hf hn0
      have hg' := knownLoc hg rfl
      subst gv
      obtain ⟨hflag,h⟩ := cmpGuardKnown (b0:=false) (b1:=false) (b2:=true) h hf hn0 (.loc rfl) .lit
      have hg1 : 1<g := flagGT hflag
      obtain ⟨hflag,h⟩ := cmpGuardKnown (b0:=true) (b1:=false) (b2:=false) h hf hn0 (.loc rfl) (.loc rfl)
      have hgn : g<n := flagLT hflag
      obtain ⟨len,hl,h⟩ := letInv h
      -- The length is only natural if fsv is a tuple; next guard forces the kind.
      obtain ⟨l,z,hl',hz,hflag,h⟩ := cmpGuardInv (b0:=false) (b1:=true) (b2:=true) h hf hn0
      have hl0 := knownLoc hl' rfl
      subst len
      obtain ⟨fs,hfsv,hfl⟩ := lengthNatural hl
      have hfs' := knownLoc hfsv rfl
      subst fsv
      subst l
      obtain ⟨hflag,h⟩ := cmpGuardKnown (b0:=false) (b1:=false) (b2:=true) h hf hn0 (.loc rfl) .lit
      have hfs : 0<fs.length := flagGT hflag
      have h := letKnown (subVal rfl) h
      obtain ⟨p,hcall,h⟩ := guardInv h hf hn0
      have hrows := callBodyInv (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons .lit (.cons .lit (.cons .lit (.cons (.loc rfl) .nil)))))))) (d:=rowsDef) rfl rfl hcall
      obtain ⟨x,y,e,hx,hy,he,h⟩ := compareCaseInv h hn0
      obtain ⟨c,hpow⟩ := powCorrect g (n-1) n hgn (by omega)
      have hpow' := valUnique hx (callKnown (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) .nil))) (d:=powDef) rfl rfl hpow)
      have hy' := litInv hy
      simp at hpow' hy'
      subst x; subst y
      by_cases hlt:g^(n-1)%n<1
      · simp [kOrder,hlt,findArm] at he
        subst e
        exact False.elim (hf (litInv h))
      · by_cases heq:g^(n-1)%n=1
        · exact .node hn2 hg1 hgn hfs rfl hrows heq
        · simp [kOrder,hlt,heq,findArm] at he
          subst e
          exact False.elim (hf (litInv h))
    | succ j => simp [findArm] at he

#print axioms primeFact
end LoomE3.ShelfPrime
