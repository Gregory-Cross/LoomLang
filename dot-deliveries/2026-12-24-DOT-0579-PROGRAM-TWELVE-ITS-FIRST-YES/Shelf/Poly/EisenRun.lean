import Shelf.Poly.ShiftShape
namespace LoomE3.Poly12.IntList
open Generated LoomE3.Poly12
set_option linter.unusedSimpArgs false
set_option maxHeartbeats 8000000

def EisenCertGood (as : List Int) (p s : Nat) : Prop :=
  2≤as.length ∧ as.getLastD 0=1 ∧
  (p=2∨p=3∨p=5∨p=7) ∧ (s=0∨s=1) ∧
  (∀ i, i+1<as.length → Int.ofNat p ∣ coeffZ (shifted as s) i) ∧
  ¬ Int.ofNat (p*p) ∣ coeffZ (shifted as s) 0

def eisenInput (as : List Int) (p s : Nat) : Value :=
  .tuple [pl as,eisCert p s]

theorem mainEisenExtract {x : Value} (h : program.value 11 [x] = some (ans 1)) :
    ∃ as p s, x=eisenInput as p s ∧ EisenCertGood as p s := by
  obtain ⟨as,cert,hx,hn,hm,hc⟩ := main_monic h
  obtain ⟨p,s,rfl,he⟩ := claimExtract hc
  obtain ⟨hl,ht⟩ := shiftedShape as s hm
  have hne : shifted as s ≠ [] := by intro hh; simp [hh] at hl; omega
  rw [eisenVal p s hne] at he
  have hok : eisOK as p s=true := by cases hb:eisOK as p s <;> simp [hb] at he ⊢
  obtain ⟨hp,hs,hd,hc⟩ := (eisOK_iff as p s).1 hok
  exact ⟨as,p,s,hx,hn,hm,hp,hs,by simpa [hl] using hd,hc⟩

theorem claimEisenGood (as : List Int) (p s : Nat)
    (hg : EisenCertGood as p s) :
    program.value 49 [pl as,eisCert p s]=some (ans 1) := by
  obtain ⟨hn,hm,hp,hs,hd,hc⟩ := hg
  obtain ⟨hl,ht⟩ := shiftedShape as s hm
  have hne : shifted as s ≠ [] := by intro hh; simp [hh] at hl; omega
  have hok : eisOK as p s=true := (eisOK_iff as p s).2 ⟨hp,hs,by simpa [hl] using hd,hc⟩
  have he := eisenVal p s hne
  rw [hok] at he
  simp at he
  rw [f_claim_value,body_f_claim]
  simp only [ev_loc,ev_lit,ev_let,ev_call,ev_tup,ev_cas,ev_prim,ev_len,ev_get,ev_onLoc,ev_onCall,ev_cmp,evs,evArms,Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ]
  simp [eisCert,onCase,evArms,lengthEvent,qNatEq,cmp_nat,getEvent,he,ans]
  rfl

theorem mainEisenGood (as : List Int) (p s : Nat) (hg : EisenCertGood as p s) :
    program.value 11 [eisenInput as p s]=some (ans 1) := by
  have hm := monicTyped as
  rw [if_pos ⟨hg.1,hg.2.1⟩] at hm
  have hc := claimEisenGood as p s hg
  rw [main_value,body_main];read
  simp [eisenInput,lengthEvent,qNatEq,cmp_nat,getEvent,hm,hc]

theorem entryEisenIff (x : Value) :
    program.value program.entry [x]=some (ans 1) ↔
      ∃ as p s, x=eisenInput as p s ∧ EisenCertGood as p s := by
  change program.value 11 [x]=some (ans 1) ↔ _
  constructor
  · exact mainEisenExtract
  · rintro ⟨as,p,s,rfl,hg⟩; exact mainEisenGood as p s hg

theorem runEisenExtract {x σ k o} (h : Runs program σ x k o)
    (hr : o.result=.returned (ans 1)) :
    ∃ as p s, x=eisenInput as p s ∧ EisenCertGood as p s :=
  (entryEisenIff x).1 (value_of_run h hr)

theorem exactEisenPrice {x : Value} :
    (∃ as p s, x=eisenInput as p s ∧ EisenCertGood as p s) ↔
    ∃ price, Returns program x (ans 1) price := by
  constructor
  · intro hg
    exact returns_of_value ((entryEisenIff x).2 hg)
  · rintro ⟨price,h⟩
    obtain ⟨o,ho,_,hr,_⟩ := h price
    exact runEisenExtract ho (hr ⟨Nat.le_refl _,Nat.le_refl _⟩).1

#print axioms mainEisenExtract
#print axioms mainEisenGood
#print axioms runEisenExtract
#print axioms exactEisenPrice
end LoomE3.Poly12.IntList
