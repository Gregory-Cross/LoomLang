import Shelf4.Cost.LocalBound
import Shelf4.Reading
/-
Reading the bodies of program 08 with their bounds.
-/
set_option linter.unusedSimpArgs false
namespace LoomE4.Cost
set_option maxRecDepth 50000
set_option maxHeartbeats 8000000
def keepQuote (L:Limits) (s:Site) (q:Quote) (o:Option Value) : Option Value :=
  if q.price.W≤(L.quote s).W ∧ q.price.C≤(L.quote s).C then o else none
theorem keep_ok {L s q o} (h:q.price≤L.quote s) : keepQuote L s q o=o := by
  exact ite_eq_left h
theorem checked_ok {L s q v} (h:q.price≤L.quote s) : checkedQuote L s q v=some v := by
  exact ite_eq_left h

theorem ce_loc {L O env s i}:ce L O env (.loc s i)=env[i]? := rfl
theorem ce_lit {L O env s v}:ce L O env (.lit s v)=some v := rfl
theorem ce_let {L O env s a b}:ce L O env (.letIn s a b)=(ce L O env a).bind fun v=>ce L O (v::env) b := rfl
theorem ce_call {L O env s f es}:ce L O env (.call s f es)=(ceList L O env es).bind (O f) := rfl
theorem ce_prim {L O env s op l r}:ce L O env (.prim s op l r)=
  (ce L O env l).bind fun x=>(ce L O env r).bind fun y=>checkedQuote L s (primEvent op x y).1 (primEvent op x y).2 := rfl
theorem ce_len {L O env s e}:ce L O env (.len s e)=
  (ce L O env e).bind fun v=>checkedQuote L s (lengthEvent v).1 (lengthEvent v).2 := rfl
theorem ce_get {L O env s e i}:ce L O env (.get s e i)=
  (ce L O env e).bind fun v=>(ce L O env i).bind fun w=>checkedQuote L s (getEvent v w).1 (getEvent v w).2 := rfl
theorem ce_on {L O env s e c arms}:ce L O env (.caseOf s e c arms none)=
  (ce L O env e).bind fun w=>onCase c w fun v j=>ceArms L O env s v j none arms := by
  rw [ce]
  congr 1

theorem ce_cmp {L O env s s' l r a b c}
    (h0:L.mask s 0=true) (h1:L.mask s 1=true) (h2:L.mask s 2=true) :
    ce L O env (.caseOf s (.prim s' .compare l r) ⟨"order",3⟩ [(0,a),(1,b),(2,c)] none) =
    (ce L O env l).bind fun x=>(ce L O env r).bind fun y=>
      keepQuote L s' (primEvent .compare x y).1 (cmp x y (ce L O (.tuple []::env) a)
        (ce L O (.tuple []::env) b) (ce L O (.tuple []::env) c)) := by
  rw [ce_on,ce_prim]
  cases ce L O env l <;> cases ce L O env r <;> try rfl
  rename_i x y
  simp only [Option.bind_some,checkedQuote,keepQuote]
  split
  · cases x <;> cases y <;> try rfl
    rename_i x y
    simp only [primEvent,orderOf,order,onCase,ite_true,cmp,ceArms,h0,h1,h2]
    split
    · rfl
    · split <;> rfl
  · rfl

theorem ce_test {L O env s s' s₂ s₃ s₄ s₅ l r e0 e1} {i j k:Nat}
    (hi:i<2) (hj:j<2) (hk:k<2)
    (hm0:L.mask s 0=true) (hm1:L.mask s 1=true)
    (ho0:L.mask s' 0=true) (ho1:L.mask s' 1=true) (ho2:L.mask s' 2=true) :
    ce L O env (.caseOf s (.caseOf s' (.prim s₂ .compare l r) ⟨"order",3⟩
        [(0,.lit s₃ (.case ⟨"truth",2⟩ i (.tuple []))),
         (1,.lit s₄ (.case ⟨"truth",2⟩ j (.tuple []))),
         (2,.lit s₅ (.case ⟨"truth",2⟩ k (.tuple [])))] none)
        ⟨"truth",2⟩ [(0,e0),(1,e1)] none)
    = (ce L O env l).bind fun x=>(ce L O env r).bind fun y=>
      keepQuote L s₂ (primEvent .compare x y).1 (test i j k x y
        (ce L O (.tuple []::env) e0) (ce L O (.tuple []::env) e1)) := by
  rw [ce_on,ce_cmp ho0 ho1 ho2]
  cases ce L O env l <;> cases ce L O env r <;> try rfl
  rename_i x y
  simp only [Option.bind_some,keepQuote]
  split
  · cases x <;> cases y <;> try rfl
    rename_i x y
    have ht {n:Nat} (hn:n<2) :
      onCase ⟨"truth",2⟩ (.case ⟨"truth",2⟩ n (.tuple []))
        (fun v z=>ceArms L O env s v z none [(0,e0),(1,e1)]) =
      if n=1 then ce L O (.tuple []::env) e1 else ce L O (.tuple []::env) e0 := by
      have h:n=0∨n=1 := by omega
      rcases h with rfl|rfl <;> simp [onCase,ceArms,hm0,hm1]
    simp only [cmp,test,tag,ce_lit]
    split
    · simp only [ite_true,Option.bind_some,ht hi]
    · split
      · simp only [ite_true,Option.bind_some,ht hj]
      · simp only [Option.bind_some,ht hk]
  · rfl

end LoomE4.Cost
