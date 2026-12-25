import Shelf.Poly.Arithmetic
/-
Which inputs program 12 accepts, for each of its two kinds of certificate (`EisenCertGood`, `ModCertGood`), and that the polynomial then has no
rational factor.
-/
set_option linter.unusedSimpArgs false
set_option linter.unusedVariables false
set_option linter.unnecessarySimpa false
set_option linter.deprecated false

namespace LoomE3.Poly12.IntList
open Generated LoomE3.Poly12
set_option maxHeartbeats 8000000
set_option linter.unusedSimpArgs false

def lowerOK (p : Nat) : List Int → Bool
  | [] => true
  | [_] => true
  | a::b::as => intRes a p == 0 && lowerOK p (b::as)

theorem lowerVal (p : Nat) (hp : 0<p) (a : Int) (as : List Int) :
  program.value 24 [pl (a::as), .nat p] =
    some (.nat (if lowerOK p (a::as) then 1 else 0)) := by
  induction as generalizing a with
  | nil =>
    rw [f_eisenlower_value,body_f_eisenlower]; read
    simp [pl_cons,pl,vl,Value.empty,lengthEvent,getEvent,qNatEq,cmp_nat,lowerOK]
  | cons b bs ih =>
    rw [f_eisenlower_value,body_f_eisenlower]; read
    simp [pl_cons,lengthEvent,getEvent,qNatEq,cmp_nat,bridge,remLaw a p hp,ih,lowerOK]
    by_cases h : intRes a p=0 <;> simp [h,cmp_nat,bridge]
    exact ih b

end LoomE3.Poly12.IntList

namespace LoomE3.Poly12.IntList
open Generated LoomE3.Poly12
set_option maxHeartbeats 12000000
set_option linter.unusedSimpArgs false

def shifted (as : List Int) (s : Nat) := if s=0 then as else shiftP as

def eisOK (as : List Int) (p s : Nat) : Bool :=
  decide (p=2 ∨ p=3 ∨ p=5 ∨ p=7) && decide (s=0 ∨ s=1) &&
  lowerOK p (shifted as s) && (intRes ((shifted as s).headD 0) (p*p) != 0)

/-- No shape promise on the prime or shift is needed in the inversion. The polynomial
is the exact list produced by entry's separately proved arbitrary-value guard. -/
theorem eisenVal {as : List Int} (p s : Nat)
    (hne : shifted as s ≠ []) :
    program.value 25 [pl as,.nat p,.nat s] = some (.nat (if eisOK as p s then 1 else 0)) := by
  rw [f_eisen_value,body_f_eisen]; read
  simp only [primeVal,Option.bind_some,cmp_nat,bridge]
  by_cases hp : p=2 ∨ p=3 ∨ p=5 ∨ p=7
  · simp only [hp,ite_true,Nat.lt_irrefl,ite_false,Option.bind_some,bridge,cmp_nat]
    by_cases hs0:s=0
    · subst s
      simp [shifted] at hne
      obtain ⟨a,as',rfl⟩ := List.exists_cons_of_ne_nil hne
      have hpos : 0<p := by omega
      simp [shifted,eisOK,hp,cmp_nat,bridge,lowerVal p hpos a as',pl_cons,getEvent,nmulVal,remLaw a (p*p) (Nat.mul_pos hpos hpos)]
      have hl := lowerVal p hpos a as'
      simp only [pl_cons] at hl
      rw [hl]
      cases h : lowerOK p (a::as') <;> simp [h,cmp_nat,bridge]
      all_goals by_cases hr : intRes a (p*p)=0 <;> simp [hr,bridge,cmp_nat]
    · by_cases hs1:s=1
      · subst s
        have hpos:0<p := by omega
        have hn : shiftP as ≠ [] := by simpa [shifted] using hne
        obtain ⟨a,as',ha⟩ := List.exists_cons_of_ne_nil hn
        simp [eisOK,shifted,hp,cmp_nat,bridge,actualShift,ha,lowerVal p hpos a as',pl_cons,getEvent,nmulVal,remLaw a (p*p) (Nat.mul_pos hpos hpos)]
        have hl := lowerVal p hpos a as'
        simp only [pl_cons] at hl
        rw [hl]
        cases h : lowerOK p (a::as') <;> simp [h,cmp_nat,bridge]
        all_goals by_cases hr : intRes a (p*p)=0 <;> simp [hr,bridge,cmp_nat]
      · simp [eisOK,hp,hs0,hs1,cmp_nat,bridge]
  · simp [eisOK,hp,cmp_nat,bridge]

theorem primeWrong (p : Value) (h : ∀ n, p ≠ .nat n) :
    program.value 22 [p] = some Value.none := by
  rw [f_prime_value,body_f_prime];read
  cases p with
  | nat n => exact False.elim (h n rfl)
  | case c j w => simp [cmp,bridge,Value.none]
  | tuple vs => simp [cmp,bridge,Value.none]

theorem eisenArgs {f p s : Value} (h : program.value 25 [f,p,s]=some (.nat 1)) :
    ∃ pn sn, p=.nat pn ∧ s=.nat sn := by
  rw [f_eisen_value,body_f_eisen] at h
  simp only [ev_loc,ev_lit,ev_let,ev_call,ev_tup,ev_prim,ev_len,ev_get,ev_cmp,evs,evArms,Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ] at h
  cases p with
  | tuple vs => simp [primeWrong (.tuple vs) (by intro; simp),cmp,Value.none] at h
  | case c j w => simp [primeWrong (.case c j w) (by intro; simp),cmp,Value.none] at h
  | nat pn =>
    refine ⟨pn,?_⟩
    cases s with
    | nat sn => exact ⟨sn,rfl,rfl⟩
    | tuple vs =>
      by_cases hp : pn=2 ∨ pn=3 ∨ pn=5 ∨ pn=7 <;> simp [primeVal,hp,cmp_nat,cmp,bridge,Value.none] at h
    | case c j w =>
      by_cases hp : pn=2 ∨ pn=3 ∨ pn=5 ∨ pn=7 <;> simp [primeVal,hp,cmp_nat,cmp,bridge,Value.none] at h

end LoomE3.Poly12.IntList

namespace LoomE3.Poly12.IntList
open Generated LoomE3.Poly12
set_option maxHeartbeats 15000000
set_option linter.unusedSimpArgs false

def eisCert (p s : Nat) : Value := .case ⟨"claim",3⟩ 1 (.tuple [.nat p,.nat s])

theorem cmpNotAns (x y : Value) (a b c : Option Value)
    (ha : a ≠ some (ans 1)) (hb : b ≠ some (ans 1)) (hc : c ≠ some (ans 1)) :
    cmp x y a b c ≠ some (ans 1) := by
  cases x <;> cases y <;> simp [cmp,Value.none,ans] at *
  split <;> first | assumption | (split <;> assumption)

theorem bindNotAns (a : Option Value) (f : Value → Option Value)
    (hf : ∀ v, f v ≠ some (ans 1)) : a.bind f ≠ some (ans 1) := by
  cases a <;> simp [hf]

theorem claimExtract {f cert : Value}
    (h : program.value 49 [f,cert]=some (ans 1)) :
    ∃ p s : Nat, cert=eisCert p s ∧ program.value 25 [f,.nat p,.nat s]=some (.nat 1) := by
  rw [f_claim_value,body_f_claim] at h
  simp only [ev_loc,ev_lit,ev_let,ev_call,ev_tup,ev_cas,ev_prim,ev_len,ev_get,ev_onLoc,ev_onCall,ev_cmp,evs,evArms,Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ] at h
  cases cert with
  | nat n => simp [onCase,Value.none,ans] at h
  | tuple vs => simp [onCase,Value.none,ans] at h
  | case c j w =>
    by_cases hc:c=⟨"claim",3⟩
    · subst c
      cases j with
      | zero =>
        simp [onCase,evArms] at h
        -- answer.0 branch cannot construct answer.1
        exfalso
        revert h
        simp [ans,Value.none]
        apply bindNotAns; intro
        apply cmpNotAns
        · simp [ans]
        · apply bindNotAns; intro
          apply cmpNotAns <;> simp [ans]
        · simp [ans]
      | succ j =>
        cases j with
        | zero =>
          simp [onCase,evArms] at h
          cases w with
          | nat n => simp [lengthEvent,qNatEq_all,cmp_nat,Value.none,ans] at h
          | case c j w => simp [lengthEvent,qNatEq_all,cmp_nat,Value.none,ans] at h
          | tuple vs =>
            cases vs with
            | nil => simp [lengthEvent,qNatEq,cmp_nat,ans] at h
            | cons p ps =>
              cases ps with
              | nil => simp [lengthEvent,qNatEq,cmp_nat,ans] at h
              | cons s ss =>
                cases ss with
                | nil =>
                  simp [lengthEvent,qNatEq,cmp_nat,getEvent] at h
                  cases he : program.value 25 [f,p,s] with
                  | none => simp [he] at h
                  | some v =>
                    rw [he] at h
                    cases v <;> simp [cmp,ans,Value.none] at h
                    rename_i n
                    by_cases hn:n=1
                    · subst n
                      obtain ⟨pn,sn,rfl,rfl⟩ := eisenArgs he
                      exact ⟨pn,sn,rfl,he⟩
                    · simp [hn] at h
                | cons a as =>
                  have hlen : (p::s::a::as).length ≠ 2 := by simp
                  simp [lengthEvent,qNatEq,cmp_nat,hlen,ans] at h
        | succ j =>
          cases j with
          | zero =>
            simp [onCase,evArms] at h
            exfalso
            revert h
            simp [ans,Value.none]
            apply bindNotAns; intro
            apply cmpNotAns <;> simp [ans]
          | succ j =>
            simp [onCase,evArms,Value.none,ans] at h
    · simp [onCase,hc,Ne.symm hc,Value.none,ans] at h

end LoomE3.Poly12.IntList

namespace LoomE3.Poly12.IntList
open Generated LoomE3.Poly12
set_option linter.unusedSimpArgs false

theorem residueZero (a : Int) (p : Nat) (hp : 0<p) : intRes a p = 0 ↔ (Int.ofNat p) ∣ a := by
  have h : 0 ≤ a % Int.ofNat p := Int.emod_nonneg _ (by exact Int.ofNat_ne_zero.2 (Nat.ne_of_gt hp))
  unfold intRes
  rw [Int.toNat_eq_zero]
  constructor
  · intro he
    have hz : a % Int.ofNat p = 0 := by omega
    exact Int.dvd_of_emod_eq_zero hz
  · intro hd
    have hz : a % Int.ofNat p = 0 := Int.emod_eq_zero_of_dvd hd
    omega

theorem lowerOK_iff (p : Nat) (hp : 0<p) (as : List Int) :
  lowerOK p as = true ↔ ∀ i, i+1<as.length → (Int.ofNat p) ∣ coeffZ as i := by
  induction as with
  | nil => simp [lowerOK]
  | cons a as ih =>
    cases as with
    | nil => simp [lowerOK]
    | cons b bs =>
      simp only [lowerOK,Bool.and_eq_true,beq_iff_eq,residueZero a p hp,ih]
      constructor
      · rintro ⟨ha,ht⟩ i hi
        cases i with
        | zero => exact ha
        | succ i => exact ht i (by simpa using hi)
      · intro h
        exact ⟨h 0 (by simp),fun i hi => h (i+1) (by simpa using hi)⟩

theorem headCoeff (as : List Int) : as.headD 0=coeffZ as 0 := by cases as <;> rfl

theorem eisOK_iff (as : List Int) (p s : Nat) :
    eisOK as p s=true ↔
      (p=2∨p=3∨p=5∨p=7) ∧ (s=0∨s=1) ∧
      (∀ i, i+1<(shifted as s).length → Int.ofNat p ∣ coeffZ (shifted as s) i) ∧
      ¬ Int.ofNat (p*p) ∣ coeffZ (shifted as s) 0 := by
  unfold eisOK
  by_cases hp:p=2∨p=3∨p=5∨p=7
  · have hpos:0<p := by omega
    rw [headCoeff]
    simp [hp,Bool.and_eq_true,lowerOK_iff p hpos,residueZero _ _ (Nat.mul_pos hpos hpos),and_assoc]
  · simp [hp]

end LoomE3.Poly12.IntList

namespace LoomE3.Poly12.IntList
open Generated LoomE3.Poly12
set_option linter.unusedSimpArgs false

theorem scaleOne (as : List Int) : scaleP 1 as=as := by
  induction as with
  | nil => rfl
  | cons a as ih => simp [scaleP,ih]

theorem addLonger (a b : List Int) (h : a.length < b.length) :
    (addP a b).length=b.length ∧ (addP a b).getLastD 0=b.getLastD 0 := by
  induction a generalizing b with
  | nil => simp [addP]
  | cons x xs ih =>
    cases b with
    | nil => simp at h
    | cons y ys =>
      have hl : xs.length < ys.length := by simpa using h
      obtain ⟨h1,h2⟩ := ih ys hl
      have hne : addP xs ys ≠ [] := by intro hh; rw [hh] at h1; simp at h1; omega
      have hys : ys ≠ [] := by intro hh; simp [hh] at hl
      cases hb : addP xs ys with
      | nil => contradiction
      | cons z zs =>
        cases ys with
        | nil => contradiction
        | cons t ts =>
          simp [addP,consP,hb] at *
          exact ⟨h1,h2⟩

theorem mulOne (as : List Int) : mulP [1] as=as := by
  cases as with
  | nil => rfl
  | cons a as => simp [mulP,scaleOne,consP,addP]

theorem mulXOne (as : List Int) (h : as ≠ []) : mulP [1,1] as=addP as (0::as) := by
  cases as with
  | nil => contradiction
  | cons a as =>
    change addP (scaleP 1 (a::as)) (consP 0 (mulP [1] (a::as)))=_
    simp [scaleOne,mulOne,consP]

theorem shiftShape (as : List Int) (h : as.getLastD 0=1) :
    (shiftP as).length=as.length ∧ (shiftP as).getLastD 0=1 := by
  induction as with
  | nil => simp at h
  | cons a as ih =>
    cases as with
    | nil =>
      have ha : a=1 := by simpa using h
      subst a
      decide
    | cons b bs =>
      have ht : (b::bs).getLastD 0=1 := by simpa using h
      obtain ⟨hl,hm⟩ := ih ht
      have hn : shiftP (b::bs) ≠ [] := by intro he; simp [he] at hl
      rw [shiftP,mulXOne _ hn]
      obtain ⟨l1,m1⟩ := addLonger (shiftP (b::bs)) (0::shiftP (b::bs)) (by simp)
      have hcons : (consP a []).length < (addP (shiftP (b::bs)) (0 :: shiftP (b::bs))).length := by
        rw [l1]; simp only [List.length_cons,hl]
        by_cases ha:a=0 <;> simp [consP,ha]
      obtain ⟨l2,m2⟩ := addLonger (consP a []) _ hcons
      rw [l2,l1,m2,m1]
      cases hs:shiftP (b::bs) with
      | nil => contradiction
      | cons x xs =>
        simp [hs] at *
        exact ⟨hl,hm⟩

theorem shiftedShape (as : List Int) (s : Nat) (h : as.getLastD 0=1) :
    (shifted as s).length=as.length ∧ (shifted as s).getLastD 0=1 := by
  unfold shifted
  split
  · exact ⟨rfl,h⟩
  · exact shiftShape as h

end LoomE3.Poly12.IntList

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

end LoomE3.Poly12.IntList

namespace LoomE3.Poly12.IntList
open Generated LoomE3.Poly12

theorem certIrreducible {as : List Int} {p s : Nat} (h : EisenCertGood as p s) :
    MathGauss.IrreducibleQ as := by
  obtain ⟨hn,hm,hp,hs,hd,hc⟩ := h
  exact MathGauss.eisen_shift_irreducible as p s hm hn hp hs hd hc

/-- Actual return, arbitrary Value, schedule and allowance, exact submitted input and certificate. -/
theorem ordinaryEisenYes {x : Value} {σ : Schedule} {k : Pair} {o : Outcome}
    (h : Runs program σ x k o) (hr : o.result=.returned (ans 1)) :
    ∃ as : List Int, ∃ p s : Nat,
    x=eisenInput as p s ∧ EisenCertGood as p s ∧ MathGauss.IrreducibleQ as := by
  obtain ⟨as,p,s,hx,hg⟩ := runEisenExtract h hr
  exact ⟨as,p,s,hx,hg,certIrreducible hg⟩

end LoomE3.Poly12.IntList

namespace LoomE3.Poly12
open Generated IntList
set_option linter.unusedSimpArgs false
set_option maxHeartbeats 8000000

def Accepted (f : Nat) (args : List Value) : Prop := program.value f args = some (.nat 1)
def PrimeList (p : Nat) : Prop := p=2 ∨ p=3 ∨ p=5 ∨ p=7

def IrGuard (p : Nat) (fs : List Nat) : Prop :=
  2 ≤ fs.length ∧ fs.getLastD 0 = 1 ∧ PolyMath.Reduced p fs ∧
  ∀ d : List Nat, 0<d.length → 2*d.length≤fs.length-1 → PolyMath.Reduced p d →
    ¬ PolyMath.Factor p fs (d++[1])

theorem resvalid_other (v p : Value) (h0 : v ≠ .tuple []) (h2 : ∀ a t, v ≠ .tuple [a,t]) :
    program.value 28 [v,p] = some (.nat 0) := by
  rw [f_resvalid_value,body_f_resvalid];read
  cases v with
  | nat n => simp [lengthEvent,qNatEq_all,cmp_nat,Value.none]
  | case c j w => simp [lengthEvent,qNatEq_all,cmp_nat,Value.none]
  | tuple vs =>
    cases vs with
    | nil => contradiction
    | cons a as =>
      cases as with
      | nil => simp [lengthEvent,qNatEq,cmp_nat]
      | cons b bs =>
        cases bs with
        | nil => exact False.elim (h2 a b rfl)
        | cons c cs =>
          have hn : (a::b::c::cs).length ≠ 0 ∧ (a::b::c::cs).length ≠ 2 := by simp
          simp [lengthEvent,qNatEq,cmp_nat,hn]

theorem resvalid_pair (a t : Value) (p : Nat) :
    program.value 28 [.tuple [a,t],.nat p] =
      match a with
      | .nat n => if n<p then (program.value 28 [t,.nat p]).bind fun w => cmp w (.nat 1) (some (.nat 0)) (some (.nat 1)) (some (.nat 0)) else some (.nat 0)
      | _ => some Value.none := by
  rw [f_resvalid_value,body_f_resvalid];read
  simp only [lengthEvent,List.length_cons,List.length_nil,Nat.reduceAdd,qNE20,qNatEq,cmp_nat,Nat.reduceLT,ite_true,ite_false,Option.bind_some,getEvent,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.getD_some,bridge]
  cases a <;> simp [cmp,bridge,Value.none,option]
  rename_i n
  by_cases hn:n<p <;> simp [hn,bridge,cmp_nat]

theorem cmpYes {w : Option Value} (h : (w.bind fun x => cmp x (.nat 1) (some (.nat 0)) (some (.nat 1)) (some (.nat 0)))=some (.nat 1)) :
    w=some (.nat 1) := by
  cases w with
  | none => simp at h
  | some w =>
    cases w <;> simp [cmp,Value.none] at h
    rename_i n
    by_cases he:n=1
    · subst n; rfl
    · simp [he] at h

theorem resvalid_extract (v : Value) (p : Nat) (h : Accepted 28 [v,.nat p]) :
    ∃ fs : List Nat, v=nl fs ∧ PolyMath.Reduced p fs := by
  by_cases h0:v=.tuple []
  · exact ⟨[],h0,by simp [PolyMath.Reduced]⟩
  by_cases h2:∃ a t,v=.tuple [a,t]
  · obtain ⟨a,t,rfl⟩ := h2
    unfold Accepted at h
    rw [resvalid_pair] at h
    cases a with
    | nat n =>
      by_cases hn:n<p
      · simp only [hn,ite_true] at h
        obtain ⟨fs,rfl,hf⟩ := resvalid_extract t p (cmpYes h)
        exact ⟨n::fs,rfl,by simpa [PolyMath.Reduced,hn] using hf⟩
      · simp [hn] at h
    | case c j w => simp [Value.none] at h
    | tuple vs => simp [Value.none] at h
  · unfold Accepted at h
    rw [resvalid_other v (.nat p) h0 (by intro a t hh;exact h2 ⟨a,t,hh⟩)] at h
    cases h
termination_by sizeOf v
decreasing_by simp_wf; subst v; simp; omega

theorem irred_typed (p : Nat) (fs : List Nat) (h : Accepted 40 [nl fs,.nat p]) : IrGuard p fs := by
  unfold Accepted at h
  rw [f_irred_value,body_f_irred] at h
  simp only [ev_loc,ev_lit,ev_let,ev_call,ev_tup,ev_prim,ev_len,ev_get,ev_onLoc,ev_onCall,ev_cmp,evs,evArms,Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ] at h
  cases fs with
  | nil => simp [nl,Value.empty,lengthEvent,qNE00,cmp_nat,bridge] at h
  | cons a as =>
    cases as with
    | nil => simp [nl,Value.empty,lengthEvent,getEvent,qNE20,qNE00,cmp_nat,bridge] at h
    | cons b bs =>
      have hlast := lastNat a (b::bs)
      have hres := resValid (a::b::bs) p
      have hlen := nl_len (a::b::bs)
      by_cases hr : PolyMath.Reduced p (a::b::bs)
      · have hv : program.value 28 [nl (a::b::bs),.nat p] = some (.nat 1) := by
          change (∀ x ∈ a::b::bs,x<p) at hr
          rw [hres, if_pos hr]
        by_cases ht : (a::b::bs).getLastD 0=1
        · rw [ht] at hlast
          simp only [nl] at hlast hv hlen
          simp [nl,Value.empty,lengthEvent,getEvent,qNE20,cmp_nat,bridge,hlast,hv,hlen,sub_nat] at h
          refine ⟨by simp,ht,hr,?_⟩
          exact noSmallMonicDivisor p (by have hh := hr 1 (ht ▸ lastMem a (b::bs));omega) (a::b::bs) hr ((a::b::bs).length-1) (by simpa [nl] using h)
        · simp only [nl] at hlast hv hlen
          have ht' : (b::bs).getLast?.getD 0 ≠ 1 := by simpa [List.getLastD_eq_getLast?] using ht
          simp [nl,Value.empty,lengthEvent,getEvent,qNE20,cmp_nat,bridge,hlast,hv,hlen,sub_nat,ht'] at h
      · have hv : program.value 28 [nl (a::b::bs),.nat p] = some (.nat 0) := by
          change ¬ (∀ x ∈ a::b::bs,x<p) at hr
          rw [hres, if_neg hr]
        simp only [nl] at hv
        simp [nl,Value.empty,lengthEvent,getEvent,qNE20,cmp_nat,bridge,hv] at h

theorem cmpGate {a b : Option Value}
    (h : (a.bind fun w => cmp w (.nat 1) (some (.nat 0)) b (some (.nat 0))) = some (.nat 1)) :
    a=some (.nat 1) ∧ b=some (.nat 1) := by
  cases a with
  | none => simp at h
  | some v =>
    cases v <;> simp [cmp,Value.none] at h
    rename_i n
    by_cases hn:n=1
    · subst n; simpa using h
    · simp [hn] at h

theorem irred_resvalid (v p : Value) (h : Accepted 40 [v,p]) : Accepted 28 [v,p] := by
  unfold Accepted at *
  rw [f_irred_value,body_f_irred] at h
  simp only [ev_loc,ev_lit,ev_let,ev_call,ev_tup,ev_prim,ev_len,ev_get,ev_onLoc,ev_onCall,ev_cmp,evs,evArms,Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ] at h
  exact (cmpGate (cmpGate (cmpGate h).2).2).1

theorem irred_nonempty (v p : Value) (h : Accepted 40 [v,p]) : v ≠ .tuple [] := by
  intro hz
  subst v
  unfold Accepted at h
  rw [f_irred_value,body_f_irred] at h
  simp only [ev_loc,ev_lit,ev_let,ev_call,ev_tup,ev_prim,ev_len,ev_get,ev_onLoc,ev_onCall,ev_cmp,evs,evArms,Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ] at h
  simp [lengthEvent,qNE00,cmp_nat,bridge] at h

theorem resvalid_nonempty_nat (v p : Value) (h : Accepted 28 [v,p]) (hne : v ≠ .tuple []) : ∃ n,p=.nat n := by
  by_cases hp:∃ n,p=.nat n
  · exact hp
  · by_cases hv:∃ a t,v=.tuple [a,t]
    · obtain ⟨a,t,rfl⟩ := hv
      unfold Accepted at h
      rw [f_resvalid_value,body_f_resvalid] at h
      simp only [ev_loc,ev_lit,ev_let,ev_call,ev_tup,ev_prim,ev_len,ev_get,ev_onLoc,ev_onCall,ev_cmp,evs,evArms,Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ] at h
      simp only [lengthEvent,List.length_cons,List.length_nil,Nat.reduceAdd,qNE20,qNatEq,cmp_nat,Nat.reduceLT,ite_true,ite_false,Option.bind_some,getEvent,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.getD_some,bridge] at h
      cases p with
      | nat n => exact ⟨n,rfl⟩
      | case c j w => cases a <;> simp [cmp,Value.none,bridge] at h
      | tuple vs => cases a <;> simp [cmp,Value.none,bridge] at h
    · unfold Accepted at h
      rw [resvalid_other v p hne (by intro a t he; exact hv ⟨a,t,he⟩)] at h
      cases h

theorem irred_extract (v p : Value) (h : Accepted 40 [v,p]) :
    ∃ n fs,p=.nat n ∧ v=nl fs ∧ IrGuard n fs := by
  have hr := irred_resvalid v p h
  obtain ⟨n,rfl⟩ := resvalid_nonempty_nat v p hr (irred_nonempty v p h)
  obtain ⟨fs,rfl,_⟩ := resvalid_extract v n hr
  exact ⟨n,fs,rfl,rfl,irred_typed n fs h⟩

theorem factors_other (v p : Value) (h0 : v ≠ .tuple []) (h2 : ∀ a t, v ≠ .tuple [a,t]) :
    program.value 41 [v,p] = some (.nat 0) := by
  rw [f_factorsok_value,body_f_factorsok];read
  cases v with
  | nat n => simp [lengthEvent,qNatEq_all,cmp_nat,Value.none]
  | case c j w => simp [lengthEvent,qNatEq_all,cmp_nat,Value.none]
  | tuple vs =>
    cases vs with
    | nil => contradiction
    | cons a as =>
      cases as with
      | nil => simp [lengthEvent,qNatEq,cmp_nat]
      | cons b bs =>
        cases bs with
        | nil => exact False.elim (h2 a b rfl)
        | cons c cs =>
          have hn : (a::b::c::cs).length ≠ 0 ∧ (a::b::c::cs).length ≠ 2 := by simp
          simp [lengthEvent,qNatEq,cmp_nat,hn]

theorem factors_pair (a t p : Value) (h : Accepted 41 [.tuple [a,t],p]) :
    Accepted 40 [a,p] ∧ Accepted 41 [t,p] := by
  unfold Accepted at *
  rw [f_factorsok_value,body_f_factorsok] at h
  simp only [ev_loc,ev_lit,ev_let,ev_call,ev_tup,ev_prim,ev_len,ev_get,ev_onLoc,ev_onCall,ev_cmp,evs,evArms,Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ] at h
  simp only [lengthEvent,List.length_cons,List.length_nil,Nat.reduceAdd,qNE20,qNatEq,cmp_nat,Nat.reduceLT,ite_true,ite_false,Option.bind_some,getEvent,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.getD_some] at h
  exact cmpGate h

theorem factors_extract (v p : Value) (h : Accepted 41 [v,p]) :
    ∃ fs : List (List Nat),v=fl fs ∧ ∀ f∈fs, ∃ n,p=.nat n ∧ IrGuard n f := by
  by_cases h0:v=.tuple []
  · exact ⟨[],h0,by simp⟩
  by_cases h2:∃ a t,v=.tuple [a,t]
  · obtain ⟨a,t,rfl⟩ := h2
    obtain ⟨ha,ht⟩ := factors_pair a t p h
    obtain ⟨n,f,hp,rfl,hf⟩ := irred_extract a p ha
    obtain ⟨fs,rfl,hs⟩ := factors_extract t p ht
    refine ⟨f::fs,rfl,?_⟩
    intro g hg
    simp only [List.mem_cons] at hg
    rcases hg with rfl|hg
    · exact ⟨n,hp,hf⟩
    · exact hs g hg
  · unfold Accepted at h
    rw [factors_other v p h0 (by intro a t hh; exact h2 ⟨a,t,hh⟩)] at h
    cases h
termination_by sizeOf v
decreasing_by simp_wf; subst v; simp; omega

theorem prime_extract (v : Value) (h : Accepted 22 [v]) : ∃ n, v=.nat n ∧ PrimeList n := by
  cases v with
  | nat n =>
    unfold Accepted at h
    rw [primeVal] at h
    refine ⟨n,rfl,?_⟩
    unfold PrimeList
    split at h
    · assumption
    · cases h
  | tuple vs =>
    unfold Accepted at h
    rw [f_prime_value,body_f_prime] at h
    simp only [ev_loc,ev_lit,ev_let,ev_call,ev_tup,ev_prim,ev_len,ev_get,ev_onLoc,ev_onCall,ev_cmp,evs,evArms,Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ] at h
    simp [cmp,bridge,Value.none] at h
  | case c j w =>
    unfold Accepted at h
    rw [f_prime_value,body_f_prime] at h
    simp only [ev_loc,ev_lit,ev_let,ev_call,ev_tup,ev_prim,ev_len,ev_get,ev_onLoc,ev_onCall,ev_cmp,evs,evArms,Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ] at h
    simp [cmp,bridge,Value.none] at h

def RowGood (as : List Int) (r : Nat × List (List Nat)) : Prop :=
  PrimeList r.1 ∧ r.2 ≠ [] ∧ (∀ f∈r.2,IrGuard r.1 f) ∧
  as.map (fun a => intRes a r.1) = (factorProd r.2).map (fun a => intRes a r.1)

theorem row_shape (f r : Value) (h : Accepted 43 [f,r]) : ∃ p fs,r=.tuple [p,fs] := by
  by_cases hr:∃ p fs,r=.tuple [p,fs]
  · exact hr
  · unfold Accepted at h
    rw [f_rowok_value,body_f_rowok] at h
    simp only [ev_loc,ev_lit,ev_let,ev_call,ev_tup,ev_prim,ev_len,ev_get,ev_onLoc,ev_onCall,ev_cmp,evs,evArms,Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ] at h
    cases r with
    | nat n => simp [lengthEvent,qNatEq_all,cmp_nat,Value.none] at h
    | case c j w => simp [lengthEvent,qNatEq_all,cmp_nat,Value.none] at h
    | tuple rs =>
      cases rs with
      | nil => simp [lengthEvent,qNatEq,cmp_nat] at h
      | cons a as =>
        cases as with
        | nil => simp [lengthEvent,qNatEq,cmp_nat] at h
        | cons b bs =>
          cases bs with
          | nil => exact False.elim (hr ⟨a,b,rfl⟩)
          | cons c cs =>
            have hn : (a::b::c::cs).length ≠ 2 := by simp
            simp [lengthEvent,qNatEq,cmp_nat,hn] at h

theorem row_pair (as : List Int) (p fs : Value) (h : Accepted 43 [pl as,.tuple [p,fs]]) :
    ∃ n gs,p=.nat n ∧ fs=fl gs ∧ RowGood as (n,gs) := by
  unfold Accepted at h
  rw [f_rowok_value,body_f_rowok] at h
  simp only [ev_loc,ev_lit,ev_let,ev_call,ev_tup,ev_prim,ev_len,ev_get,ev_onLoc,ev_onCall,ev_cmp,evs,evArms,Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ] at h
  simp only [lengthEvent,List.length_cons,List.length_nil,Nat.reduceAdd,qNE20,qNatEq,cmp_nat,Nat.reduceLT,ite_true,ite_false,Option.bind_some,getEvent,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.getD_some] at h
  obtain ⟨hp,h⟩ := cmpGate h
  obtain ⟨hempty,h⟩ := cmpGate h
  obtain ⟨hfs,h⟩ := cmpGate h
  obtain ⟨n,rfl,hn⟩ := prime_extract p hp
  obtain ⟨gs,rfl,hguard⟩ := factors_extract fs (.nat n) hfs
  have hne : gs ≠ [] := by
    intro he; subst gs
    simp [fl,vl,Value.empty,lengthEvent,qNE00,cmp_nat,bridge] at hempty
  have hg : ∀ f∈gs, IrGuard n f := by
    intro f hf
    obtain ⟨m,hm,hi⟩ := hguard f hf
    cases hm
    exact hi
  have hnpos : 0<n := by unfold PrimeList at hn; omega
  have hprod := actualFactorProd gs
  change program.value 42 [fl gs] = _ at hprod
  simp only [actualRes as n hnpos,hprod,actualRes (factorProd gs) n hnpos,Option.bind_some] at h
  have heq := cmpYes h
  rw [nlistEq] at heq
  split at heq
  · exact ⟨n,gs,rfl,rfl,hn,hne,hg,by assumption⟩
  · cases heq

theorem row_extract (as : List Int) (r : Value) (h : Accepted 43 [pl as,r]) :
    ∃ p fs,r=.tuple [.nat p,fl fs] ∧ RowGood as (p,fs) := by
  obtain ⟨p,fs,rfl⟩ := row_shape (pl as) r h
  obtain ⟨n,gs,rfl,rfl,hg⟩ := row_pair as p fs h
  exact ⟨n,gs,rfl,hg⟩

theorem rows_other (v f : Value) (h0 : v ≠ .tuple []) (h2 : ∀ a t, v ≠ .tuple [a,t]) :
    program.value 44 [f,v] = some (.nat 0) := by
  rw [f_rowsok_value,body_f_rowsok];read
  cases v with
  | nat n => simp [lengthEvent,qNatEq_all,cmp_nat,Value.none]
  | case c j w => simp [lengthEvent,qNatEq_all,cmp_nat,Value.none]
  | tuple vs =>
    cases vs with
    | nil => contradiction
    | cons a as =>
      cases as with
      | nil => simp [lengthEvent,qNatEq,cmp_nat]
      | cons b bs =>
        cases bs with
        | nil => exact False.elim (h2 a b rfl)
        | cons c cs =>
          have hn : (a::b::c::cs).length ≠ 0 ∧ (a::b::c::cs).length ≠ 2 := by simp
          simp [lengthEvent,qNatEq,cmp_nat,hn]

theorem rows_pair (a t f : Value) (h : Accepted 44 [f,.tuple [a,t]]) :
    Accepted 43 [f,a] ∧ Accepted 44 [f,t] := by
  unfold Accepted at *
  rw [f_rowsok_value,body_f_rowsok] at h
  simp only [ev_loc,ev_lit,ev_let,ev_call,ev_tup,ev_prim,ev_len,ev_get,ev_onLoc,ev_onCall,ev_cmp,evs,evArms,Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ] at h
  simp only [lengthEvent,List.length_cons,List.length_nil,Nat.reduceAdd,qNE20,qNatEq,cmp_nat,Nat.reduceLT,ite_true,ite_false,Option.bind_some,getEvent,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.getD_some] at h
  exact cmpGate h

theorem rows_extract (as : List Int) (v : Value) (h : Accepted 44 [pl as,v]) :
    ∃ rs : List (Nat × List (List Nat)),v=rl rs ∧ ∀ r∈rs,RowGood as r := by
  by_cases h0:v=.tuple []
  · exact ⟨[],h0,by simp⟩
  by_cases h2:∃ a t,v=.tuple [a,t]
  · obtain ⟨a,t,rfl⟩ := h2
    obtain ⟨ha,ht⟩ := rows_pair a t (pl as) h
    obtain ⟨p,fs,rfl,hg⟩ := row_extract as a ha
    obtain ⟨rs,rfl,hs⟩ := rows_extract as t ht
    refine ⟨(p,fs)::rs,rfl,?_⟩
    intro r hr
    simp only [List.mem_cons] at hr
    rcases hr with rfl|hr
    · exact hg
    · exact hs r hr
  · unfold Accepted at h
    rw [rows_other v (pl as) h0 (by intro a t hh; exact h2 ⟨a,t,hh⟩)] at h
    cases h
termination_by sizeOf v
decreasing_by simp_wf; subst v; simp; omega

theorem pl_len (as : List Int) : program.value 13 [pl as] = some (.nat as.length) := by
  -- pl is vl mapped z; inspect its definition.
  unfold pl
  simpa using lenVal (as.map IntList.z)

theorem mod_extract (as : List Int) (v : Value) (h : Accepted 48 [pl as,v]) :
    ∃ rs : List (Nat × List (List Nat)),v=rl rs ∧ rs≠[] ∧ as.length<8 ∧
      (∀ r∈rs,RowGood as r) ∧ ∀ j,1≤j → 2*j≤as.length-1 → allDegree rs j=false := by
  unfold Accepted at h
  rw [f_mod_value,body_f_mod] at h
  simp only [ev_loc,ev_lit,ev_let,ev_call,ev_tup,ev_prim,ev_len,ev_get,ev_onLoc,ev_onCall,ev_cmp,evs,evArms,Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ] at h
  obtain ⟨hlen,h⟩ := cmpGate h
  obtain ⟨hempty,h⟩ := cmpGate h
  obtain ⟨hrows,h⟩ := cmpGate h
  obtain ⟨rs,rfl,hg⟩ := rows_extract as v hrows
  have hne : rs ≠ [] := by intro he;subst rs;simp [rl,vl,Value.empty,lengthEvent,qNE00,cmp_nat,bridge] at hempty
  have hlt : as.length<8 := by
    by_cases hn : as.length < 8
    · exact hn
    · exfalso
      by_cases he:as.length=8 <;> simp [pl_len,add_nat,cmp_nat,bridge,hn,he] at hlen
  have hex : excludeDegree rs (as.length-1) 1=true := by
    simp only [pl_len,sub_nat,Option.bind_some,excludeVal] at h
    cases he : excludeDegree rs (as.length-1) 1 <;> simp [he,natBool] at h ⊢
  exact ⟨rs,rfl,hne,hlt,hg, (exclude_iff rs (as.length-1) 1).1 hex⟩

theorem cmpGateResult {a b : Option Value} {r : Value}
    (hn : r ≠ .nat 0) (hno : r ≠ Value.none)
    (h : (a.bind fun w => cmp w (.nat 1) (some (.nat 0)) b (some (.nat 0))) = some r) :
    a=some (.nat 1) ∧ b=some r := by
  cases a with
  | none => simp at h
  | some v =>
    cases v <;> simp [cmp,Value.none] at h
    all_goals try exact False.elim (hno (by rw [← h];rfl))
    rename_i n
    by_cases he:n=1
    · subst n; simpa using h
    · simp [he] at h
      exact False.elim (hn h.symm)

theorem claim2_extract (as : List Int) (cert : Value)
    (h : program.value 49 [pl as,cert] = some (ans 2)) :
    ∃ v, cert=.case ⟨"claim",3⟩ 2 v ∧ Accepted 48 [pl as,v] := by
  rw [f_claim_value,body_f_claim] at h
  simp only [ev_loc,ev_lit,ev_let,ev_call,ev_tup,ev_prim,ev_cas,ev_len,ev_get,ev_onLoc,ev_onCall,ev_cmp,evs,evArms,Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ] at h
  cases cert with
  | nat n => simp [onCase,Value.none,ans,option] at h
  | tuple vs => simp [onCase,Value.none,ans,option] at h
  | case c j v =>
    by_cases hc : c=⟨"claim",3⟩
    · subst c
      simp only [onCase,ite_true] at h
      have hn : ans 2 ≠ Value.nat 0 := by simp [ans]
      have hno : ans 2 ≠ Value.none := by simp [ans,Value.none,option]
      by_cases h0 : 0=j
      · subst j
        simp only [ite_true] at h
        have h' := (cmpGateResult hn hno (cmpGateResult hn hno h).2).2
        simp [ans] at h'
      · simp only [h0,ite_false] at h
        by_cases h1:1=j
        · subst j
          simp only [ite_true] at h
          have h' := (cmpGateResult hn hno (cmpGateResult hn hno h).2).2
          simp [ans] at h'
        · simp only [h1,ite_false] at h
          by_cases h2:2=j
          · subst j
            simp only [ite_true] at h
            exact ⟨v,rfl,(cmpGateResult hn hno h).1⟩
          · simp [h2] at h
    · simp [onCase,hc,Value.none,ans,option] at h

theorem runAnswerTwo_extract {x σ k o} (h : Runs program σ x k o) (hr : o.result=.returned (ans 2)) :
    ∃ as : List Int,∃ rs : List (Nat × List (List Nat)),
    x=.tuple [pl as,.case ⟨"claim",3⟩ 2 (rl rs)] ∧ 2≤as.length ∧ as.getLastD 0=1 ∧
    rs≠[] ∧ as.length<8 ∧ (∀ r∈rs,RowGood as r) ∧
    ∀ j,1≤j → 2*j≤as.length-1 → allDegree rs j=false := by
  obtain ⟨as,cert,hx,hl,ht,hc⟩ := run_monic h hr
  obtain ⟨v,rfl,hm⟩ := claim2_extract as cert hc
  obtain ⟨rs,rfl,hn,hlen,hg,he⟩ := mod_extract as v hm
  exact ⟨as,rs,hx,hl,ht,hn,hlen,hg,he⟩

def imod (p : Nat) (as : List Int) : List Nat := as.map fun a => intRes a p

theorem intRes_cast (a : Int) (p : Nat) (hp : 0<p) :
    (intRes a p : Int) = a % (p:Int) := by
  unfold intRes
  simp only [Int.ofNat_eq_natCast]
  exact Int.toNat_of_nonneg (Int.emod_nonneg _ (Int.natCast_ne_zero.mpr (by omega)))

theorem coeff_imod (p : Nat) (hp : 0<p) (as : List Int) (i : Nat) :
    (PolyMath.coeff (imod p as) i : Int) = coeffZ as i % (p:Int) := by
  induction as generalizing i with
  | nil => simp [imod,PolyMath.coeff,coeffZ]
  | cons a as ih =>
    cases i with
    | zero => exact intRes_cast a p hp
    | succ i => exact ih i

theorem conv_imod (p : Nat) (hp : 0<p) (a b : List Int) (i : Nat) :
    (PolyMath.coeff (PolyMath.mul (imod p a) (imod p b)) i : Int) % (p:Int) =
      convZ a b i % (p:Int) := by
  induction a generalizing i with
  | nil => simp [imod,PolyMath.mul,PolyMath.coeff,convZ]
  | cons c cs ih =>
    change (PolyMath.coeff (PolyMath.mul (intRes c p :: imod p cs) (imod p b)) i : Int) % (p:Int) = _
    rw [PolyMath.coeff_mul_cons]
    cases i with
    | zero =>
      simp only [PolyMath.coeff, Nat.add_zero,convZ,Int.natCast_mul,intRes_cast c p hp,coeff_imod p hp b 0]
      exact (Int.mul_emod c (coeffZ b 0) (p:Int)).symm
    | succ i =>
      simp only [PolyMath.coeff,convZ,Int.natCast_add,Int.natCast_mul,intRes_cast c p hp,coeff_imod p hp b (i+1)]
      rw [Int.add_emod,ih,← Int.mul_emod]
      exact (Int.add_emod _ _ _).symm

theorem imod_mul (p : Nat) (hp : 0<p) (a b : List Int) :
    PolyMath.Congruent p (imod p (mulP a b)) (PolyMath.mul (imod p a) (imod p b)) := by
  intro i
  apply Int.ofNat_inj.mp
  rw [Int.natCast_emod,Int.natCast_emod,coeff_imod p hp,coeff_mulP,Int.emod_emod,conv_imod p hp]

theorem imod_monic (p : Nat) (hp : 1<p) (as : List Int) (ha : as.getLastD 0=1) :
    (imod p as).getLastD 0=1 ∧ (imod p as).length=as.length := by
  unfold imod
  have hz : intRes 0 p=0 := by simp [intRes]
  have h1 : intRes 1 p=1 := by
    unfold intRes
    simp only [Int.ofNat_eq_natCast]
    have hh : (1:Int) < (p:Int) := by omega
    rw [Int.emod_eq_of_lt (a:=1) (by decide) hh]
    rfl
  rw [← hz,List.getLastD_map,ha,h1,List.length_map]
  exact ⟨rfl,rfl⟩

/-- The remaining pure finite-field bridge is explicit, independent of the runtime.
Every prime row has sum-of-listed-positions degree for each monic integer divisor. -/
def RowDivisorDegree : Prop :=
  ∀ as g h : List Int, ∀ r : Nat × List (List Nat),
  as.getLastD 0=1 → 2≤as.length → g.getLastD 0=1 → 2≤g.length →
  h.getLastD 0=1 → 2≤h.length → as=mulP g h → RowGood as r →
  allowDegree r.2 (g.length-1)=true

/-- Gauss + choose smaller monic integer factor.
QReducible denotes existence of a proper factorization over Q[X]. -/
def RationalTransfer (QReducible : List Int → Prop) : Prop :=
  ∀ as, as.getLastD 0=1 → 2≤as.length → QReducible as →
  ∃ g h : List Int,g.getLastD 0=1 ∧ 2≤g.length ∧ h.getLastD 0=1 ∧ 2≤h.length ∧
    as=mulP g h ∧ 2*(g.length-1)≤as.length-1

theorem modRowsSound (H : RowDivisorDegree) (QReducible : List Int → Prop)
    (G : RationalTransfer QReducible)
    {as : List Int} {rs : List (Nat × List (List Nat))}
    (hmono : as.getLastD 0=1) (hlen : 2≤as.length)
    (hrows : ∀ r∈rs, RowGood as r)
    (hex : ∀ j,1≤j → 2*j≤as.length-1 → allDegree rs j=false) :
    ¬ QReducible as := by
  intro hq
  obtain ⟨g,h,hgm,hgl,hhm,hhl,hprod,hsmall⟩ := G as hmono hlen hq
  have ha : allDegree rs (g.length-1)=true := by
    unfold allDegree
    apply List.all_eq_true.mpr
    intro r hr
    exact H as g h r hmono hlen hgm hgl hhm hhl hprod (hrows r hr)
  rw [hex (g.length-1) (by omega) hsmall] at ha
  cases ha

def polyProduct : List (List Nat) → List Nat
  | [] => [1]
  | f::fs => PolyMath.mul f (polyProduct fs)

theorem congruentRight {p : Nat} (a : List Nat) {b c : List Nat} (h : PolyMath.Congruent p b c) :
    PolyMath.Congruent p (PolyMath.mul a b) (PolyMath.mul a c) := by
  induction a with
  | nil => exact PolyMath.congruent_refl p _
  | cons x xs ih =>
    intro i
    rw [PolyMath.coeff_mul_cons,PolyMath.coeff_mul_cons]
    apply PolyMath.mod_add_congr
    · rw [Nat.mul_mod x (PolyMath.coeff b i),Nat.mul_mod x (PolyMath.coeff c i),h i]
    · cases i with
      | zero => rfl
      | succ i => exact ih i

theorem imod_lift (p : Nat) (hp : 0<p) (f : List Nat) (hf : PolyMath.Reduced p f) :
    imod p (liftN f) = f := by
  induction f with
  | nil => rfl
  | cons a as ih =>
    have ha : a<p := hf a (by simp)
    have ht : PolyMath.Reduced p as := fun x hx => hf x (List.mem_cons_of_mem a hx)
    have he : intRes (Int.ofNat a) p=a := by
      apply Int.ofNat_inj.mp
      rw [intRes_cast (Int.ofNat a) p hp]
      simp only [Int.ofNat_eq_natCast]
      exact Int.emod_eq_of_lt (by omega) (Int.ofNat_lt.mpr ha)
    change intRes (Int.ofNat a) p :: imod p (liftN as) = a::as
    rw [he,ih ht]

theorem imod_factorProd (p : Nat) (hp : 1<p) (fs : List (List Nat))
    (hred : ∀ f∈fs,PolyMath.Reduced p f) :
    PolyMath.Congruent p (imod p (factorProd fs)) (polyProduct fs) := by
  induction fs with
  | nil =>
    have he : intRes 1 p=1 := by
      unfold intRes
      simp only [Int.ofNat_eq_natCast]
      have hh : (1:Int) < (p:Int) := by omega
      rw [Int.emod_eq_of_lt (a:=1) (by decide) hh]
      rfl
    simp [imod,factorProd,polyProduct,he,PolyMath.congruent_refl]
  | cons f fs ih =>
    have hf := hred f (by simp)
    have ht := ih (fun g hg => hred g (List.mem_cons_of_mem f hg))
    have h := imod_mul p (by omega) (liftN f) (factorProd fs)
    rw [imod_lift p (by omega) f hf] at h
    exact PolyMath.congruent_trans h (congruentRight f ht)

theorem row_product_congruent (as : List Int) (r : Nat × List (List Nat)) (h : RowGood as r) :
    PolyMath.Congruent r.1 (imod r.1 as) (polyProduct r.2) := by
  have hp : 1<r.1 := by have hh:=h.1;unfold PrimeList at hh;omega
  have he : imod r.1 as = imod r.1 (factorProd r.2) := h.2.2.2
  rw [he]
  exact imod_factorProd r.1 hp r.2 (fun f hf => (h.2.2.1 f hf).2.2.1)

end LoomE3.Poly12

namespace LoomE3.Poly12
open PolyMath IntList
set_option maxHeartbeats 2000000

theorem primeList_prime (p:Nat) (h:PrimeList p) : PrimeInverse.Prime p := by
  unfold PrimeList at h
  rcases h with rfl|rfl|rfl|rfl
  all_goals
    constructor
    · decide
    · intro d hd
      have hle := Nat.le_of_dvd (by decide) hd
      have hd7 : d=0∨d=1∨d=2∨d=3∨d=4∨d=5∨d=6∨d=7 := by omega
      rcases hd7 with rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl <;>
        first | decide | exact False.elim ((by decide : ¬_) hd)

theorem prod_mk (p:Nat) (hp:PrimeInverse.Prime p) (fs:List (List Nat)) :
    SubsetDegrees.prod (domain hp) (fs.map (mk p))=mk p (polyProduct fs) := by
  induction fs with
  | nil => rfl
  | cons a as ih =>
    change mulQ (mk p a) (SubsetDegrees.prod (domain hp) (as.map (mk p)))=mk p (PolyMath.mul a (polyProduct as))
    rw [ih,mul_mk]

theorem map_deg (p:Nat) (hp:PrimeInverse.Prime p) (fs:List (List Nat))
    (h:∀ f∈fs,IrGuard p f) :
    (fs.map (mk p)).map (domain hp).R.deg = fs.map degree := by
  induction fs with
  | nil => rfl
  | cons f fs ih =>
    have hf := h f (by simp)
    have htail : ∀ g∈fs,IrGuard p g := fun g hg=>h g (by simp [hg])
    have hdeg : degQ (mk p f)=f.length-1 := deg_mk (by have:=hp.1;omega)
      (degree_monic_list hp.1 f (by intro hz; have hlen:=hf.1; simp [hz] at hlen) hf.2.1)
    simp only [List.map_cons,ih htail]
    change degQ (mk p f) :: fs.map degree=degree f::fs.map degree
    rw [hdeg]; rfl

theorem chosen_subsum (fs:List (List Nat)) (k:Nat)
    (h:SubsetDegrees.Chosen (fs.map degree) k) : Subsum fs k := by
  induction fs generalizing k with
  | nil =>
    cases h
    exact .nil
  | cons f fs ih =>
    change SubsetDegrees.Chosen (degree f::fs.map degree) k at h
    cases h with
    | skip h => exact .skip (ih _ h)
    | take h => exact .take (ih _ h)

theorem rowDegree_proved : RowDivisorDegree := by
  intro as g h r ham hal hgm hgl hhm hhl hprod hr
  let p:=r.1
  let hp:=primeList_prime p hr.1
  have hp0:0<p := by have:=hp.1;omega
  have hgf := imod_monic p hp.1 g hgm
  have hhf := imod_monic p hp.1 h hhm
  have hgmq : Monic p (imod p g) := monic_list hp.1 _ (by
    intro hz; have h:=hgf.2;rw [hz] at h;simp at h;omega) hgf.1
  have hhmq : Monic p (imod p h) := monic_list hp.1 _ (by
    intro hz; have h:=hhf.2;rw [hz] at h;simp at h;omega) hhf.1
  have hrow := row_product_congruent as r hr
  have hmul := imod_mul p hp0 g h
  rw [←hprod] at hmul
  have he : SubsetDegrees.prod (domain hp) (r.2.map (mk p)) =
      mulQ (mk p (imod p g)) (mk p (imod p h)) := by
    rw [prod_mk,mul_mk]
    exact mk_eq.mpr (congruent_trans (congruent_symm hrow) hmul)
  have hf : ∀ a∈r.2.map (mk p), (domain hp).monic a ∧ EuclidPrime.Irred (domain hp).R a := by
    intro a ha
    rcases List.mem_map.mp ha with ⟨f,hmem,rfl⟩
    have hfg := hr.2.2.1 f hmem
    change monicQ (mk p f) ∧ EuclidPrime.Irred (euclid hp) (mk p f)
    refine ⟨(monic_mk f).mpr (monic_list hp.1 f (by intro hz;have hlen:=hfg.1; simp [hz] at hlen) hfg.2.1),?_⟩
    exact monic_irred_of_noSmall hp f hfg.1 hfg.2.1 hfg.2.2.2
  have hs := SubsetDegrees.degree_of_divisor (domain hp) (r.2.map (mk p))
    (mk p (imod p g)) (mk p (imod p h)) hf ((monic_mk _).mpr hgmq) ((monic_mk _).mpr hhmq) he
  rw [map_deg p hp r.2 hr.2.2.1] at hs
  have hgdeg : degQ (mk p (imod p g))=g.length-1 := by
    have hd := deg_mk hp0 (degree_monic_list hp.1 (imod p g) (by
      intro hz;have h:=hgf.2;rw [hz] at h;simp at h;omega) hgf.1)
    rwa [hgf.2] at hd
  change SubsetDegrees.Chosen (r.2.map degree) (degQ (mk p (imod p g))) at hs
  rw [hgdeg] at hs
  exact (allow_iff _ _).mpr (chosen_subsum _ _ hs)

open Generated

end LoomE3.Poly12

namespace LoomE3.Poly12
open Generated IntList
set_option maxHeartbeats 10000000
set_option linter.unusedSimpArgs false

theorem completion_ok {p m d e} (h : Completion p m d e) :
    e.length=m+d.length ∧ (PolyMath.Reduced p d → PolyMath.Reduced p e) := by
  induction h with
  | base => simp
  | @step m d e i hi hc ih =>
    obtain ⟨hl,hr⟩ := ih
    refine ⟨by simp at hl ⊢; omega,?_⟩
    intro hd
    apply hr
    intro n hn
    simp only [List.mem_cons] at hn
    rcases hn with rfl|hn
    · exact hi
    · exact hd n hn

theorem irdegrees_good (p : Nat) (fs : List Nat) (h : IrGuard p fs) :
    Accepted 39 [nl fs,.nat p,.nat (fs.length-1),.nat 1] := by
  obtain ⟨hl,hm,hr,hg⟩ := h
  have hp : 0<p := by
    cases fs with
    | nil => simp at hl
    | cons a as =>
      have h1 := hr 1 (hm ▸ lastMem a as)
      omega
  have hdeg : degreesN p fs (fs.length-1) 1=true := by
    apply (degrees_iff p fs (fs.length-1) 1).2
    intro j hj hjn
    apply (enum_iff p fs j []).2
    intro e he hz
    obtain ⟨helen,her⟩ := completion_ok he
    have hr' : PolyMath.Reduced p e := her (by simp [PolyMath.Reduced])
    simp at helen
    have hne : e≠[] := by intro h; simp [h] at helen; omega
    have hf := PolyMath.horner_factor hp e fs hne hr (by rwa [sameRem] at hz)
    exact hg e (by omega) (by omega) hr' hf
  unfold Accepted
  rw [degreesVal p hp fs hr (fs.length-1) 1 (by decide),hdeg]
  rfl

theorem irred_good (p : Nat) (fs : List Nat) (h : IrGuard p fs) :
    Accepted 40 [nl fs,.nat p] := by
  have hd := irdegrees_good p fs h
  unfold Accepted at *
  obtain ⟨hl,hm,hr,hg⟩ := h
  cases fs with
  | nil => simp at hl
  | cons a as =>
    cases as with
    | nil => simp at hl
    | cons b bs =>
      have hlast := lastNat a (b::bs)
      rw [hm] at hlast
      have hv := resValid (a::b::bs) p
      change (∀ x ∈ a::b::bs,x<p) at hr
      rw [if_pos hr] at hv
      have hlen := nl_len (a::b::bs)
      simp only [nl] at hlast hv hlen hd
      rw [f_irred_value,body_f_irred];read
      simp [nl,Value.empty,lengthEvent,getEvent,qNE20,cmp_nat,bridge,hlast,hv,hlen,sub_nat,hd]
      simpa using hd

theorem factors_good (p : Nat) (fs : List (List Nat)) (h : ∀ f∈fs,IrGuard p f) :
    Accepted 41 [fl fs,.nat p] := by
  induction fs with
  | nil =>
    unfold Accepted
    rw [f_factorsok_value,body_f_factorsok];read
    simp [fl,vl,Value.empty,lengthEvent,qNE00,cmp_nat]
  | cons f fs ih =>
    have ha := irred_good p f (h f (by simp))
    have ht := ih (fun x hx=>h x (by simp [hx]))
    unfold Accepted at *
    rw [f_factorsok_value,body_f_factorsok];read
    simp [fl,vl,Value.empty,lengthEvent,getEvent,qNE20,cmp_nat,bridge] at *
    simp [ha,ht,cmp_nat,bridge,qNatEq]

theorem row_good (as : List Int) (r : Nat × List (List Nat)) (h : RowGood as r) :
    Accepted 43 [pl as,.tuple [.nat r.1,fl r.2]] := by
  rcases r with ⟨p,fs⟩
  obtain ⟨hp,hne,hg,he⟩ := h
  have hn : p=2∨p=3∨p=5∨p=7 := hp
  have hp0 : 0<p := by omega
  have hprime := primeVal p
  rw [if_pos hn] at hprime
  have hfs := factors_good p fs hg
  unfold Accepted at *
  have hprod := actualFactorProd fs
  change program.value 42 [fl fs] = _ at hprod
  cases fs with
  | nil => contradiction
  | cons f fs =>
    rw [f_rowok_value,body_f_rowok];read
    simp only [lengthEvent,List.length_cons,List.length_nil,Nat.reduceAdd,qNE20,qNatEq,cmp_nat,Nat.reduceLT,ite_true,ite_false,Option.bind_some,getEvent,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.getD_some]
    have hnempty : program.value 8 [(lengthEvent (fl (f::fs))).2,.nat 0]=some (.nat 0) := qNE20
    simp only [Prod.fst,Prod.snd] at he
    simp only [hprime,hnempty,bridge,cmp_nat,Option.bind_some,hfs,hprod,actualRes as p hp0,actualRes (factorProd (f::fs)) p hp0,nlistEq,he]
    simp [fl,vl,lengthEvent,qNatEq,cmp_nat,bridge]

theorem rows_good (as : List Int) (rs : List (Nat×List (List Nat))) (h : ∀ r∈rs,RowGood as r) :
    Accepted 44 [pl as,rl rs] := by
  induction rs with
  | nil =>
    unfold Accepted
    rw [f_rowsok_value,body_f_rowsok];read
    simp [rl,vl,Value.empty,lengthEvent,qNE00,cmp_nat]
  | cons r rs ih =>
    have ha := row_good as r (h r (by simp))
    have ht := ih (fun x hx=>h x (by simp [hx]))
    unfold Accepted at *
    rw [f_rowsok_value,body_f_rowsok];read
    simp [rl,vl,Value.empty,lengthEvent,getEvent,qNE20,cmp_nat,bridge] at *
    simp [ha,ht,cmp_nat,bridge,qNatEq]

def ModCertGood (as : List Int) (rs : List (Nat×List (List Nat))) : Prop :=
  2≤as.length ∧ as.getLastD 0=1 ∧ rs≠[] ∧ as.length<8 ∧
    (∀ r∈rs,RowGood as r) ∧ ∀ j,1≤j → 2*j≤as.length-1 → allDegree rs j=false

def modInput (as : List Int) (rs : List (Nat×List (List Nat))) : Value :=
  .tuple [pl as,.case ⟨"claim",3⟩ 2 (rl rs)]

theorem mod_good (as : List Int) (rs : List (Nat×List (List Nat))) (h : ModCertGood as rs) :
    Accepted 48 [pl as,rl rs] := by
  obtain ⟨hl,hm,hne,hlt,hg,he⟩ := h
  have hr := rows_good as rs hg
  have hx := (exclude_iff rs (as.length-1) 1).2 he
  have hev := excludeVal rs (as.length-1) 1
  rw [hx] at hev
  simp [natBool] at hev
  unfold Accepted at *
  rw [f_mod_value,body_f_mod];read
  have hlen : program.value 13 [pl as] = some (.nat as.length) := pl_len as
  have hne' : program.value 8 [(lengthEvent (rl rs)).2,.nat 0]=some (.nat 0) := by cases rs <;> simp_all [rl,vl,lengthEvent,qNatEq,cmp_nat]
  simp [hlen,hr,hev,hne',bridge,cmp_nat,add_nat,sub_nat,hlt]

theorem mod_entry_good (as : List Int) (rs : List (Nat×List (List Nat))) (h : ModCertGood as rs) :
    program.value 11 [modInput as rs]=some (ans 2) := by
  have hg := mod_good as rs h
  unfold Accepted at hg
  have hc : program.value 49 [pl as,.case ⟨"claim",3⟩ 2 (rl rs)]=some (ans 2) := by
    rw [f_claim_value,body_f_claim]
    simp only [ev_loc,ev_lit,ev_let,ev_call,ev_tup,ev_cas,ev_prim,ev_len,ev_get,ev_onLoc,ev_onCall,ev_cmp,evs,evArms,Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ]
    simp [onCase,evArms,cmp_nat,hg,ans]
    rfl
  have hm := monicTyped as
  rw [if_pos ⟨h.1,h.2.1⟩] at hm
  rw [main_value,body_main];read
  simp [modInput,lengthEvent,qNatEq,cmp_nat,getEvent,hm,hc]

theorem mod_entry_extract {x : Value} (h : program.value 11 [x]=some (ans 2)) :
    ∃ as rs, x=modInput as rs ∧ ModCertGood as rs := by
  obtain ⟨as,cert,hx,hl,hm,hc⟩ := main_monic h
  obtain ⟨v,rfl,hv⟩ := claim2_extract as cert hc
  obtain ⟨rs,rfl,hn,hlen,hg,he⟩ := mod_extract as v hv
  exact ⟨as,rs,hx,hl,hm,hn,hlen,hg,he⟩

end LoomE3.Poly12

namespace LoomE3.Poly12
open Generated IntList

theorem rationalTransfer : RationalTransfer MathGauss.RationalFactor :=
  MathGauss.rational_transfer_core

/-- The second yes certifies the same submitted coefficient list over Q[X]. -/
theorem ordinaryModYes {x : Value} {σ : Schedule} {k : Pair} {o : Outcome}
    (h : Runs program σ x k o) (hr : o.result=.returned (ans 2)) :
    ∃ as : List Int, ∃ rs : List (Nat×List (List Nat)),
      x=modInput as rs ∧ ModCertGood as rs ∧ MathGauss.IrreducibleQ as := by
  obtain ⟨as,rs,hx,hl,hm,hn,hlen,hg,he⟩ := runAnswerTwo_extract h hr
  exact ⟨as,rs,hx,⟨hl,hm,hn,hlen,hg,he⟩,
    modRowsSound rowDegree_proved MathGauss.RationalFactor rationalTransfer hm hl hg he⟩

/-- Actual return, arbitrary input, schedule and grant. Both mathematical branches use
the genuine denominator-cleared rational factor definition, not an abstract predicate. -/
theorem ordinaryEitherYes {x : Value} {σ : Schedule} {k : Pair} {o : Outcome} {j : Nat}
    (h : Runs program σ x k o) (hr : o.result=.returned (ans j)) (hj : j=1 ∨ j=2) :
    ∃ as : List Int, ∃ cert : Value,
      x=.tuple [pl as,cert] ∧ 2≤as.length ∧ as.getLastD 0=1 ∧
      MathGauss.IrreducibleQ as ∧
      ((j=1 ∧ ∃ p s, cert=eisCert p s ∧ EisenCertGood as p s) ∨
       (j=2 ∧ ∃ rs, cert=.case ⟨"claim",3⟩ 2 (rl rs) ∧ ModCertGood as rs)) := by
  rcases hj with rfl|rfl
  · obtain ⟨as,p,s,hx,hg,hir⟩ := ordinaryEisenYes h hr
    exact ⟨as,eisCert p s,hx,hg.1,hg.2.1,hir,Or.inl ⟨rfl,p,s,rfl,hg⟩⟩
  · obtain ⟨as,rs,hx,hg,hir⟩ := ordinaryModYes h hr
    exact ⟨as,.case ⟨"claim",3⟩ 2 (rl rs),hx,hg.1,hg.2.1,hir,Or.inr ⟨rfl,rs,rfl,hg⟩⟩

end LoomE3.Poly12
