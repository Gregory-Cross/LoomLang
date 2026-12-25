import Shelf.Poly.MathMod
import Shelf.Poly.MathInt
import Shelf.Poly.Program
import Shelf.Reading
/-
What the helpers of program 12 return: whole numbers, lists of them, products, remainders, the search through all divisors.
-/
set_option linter.unusedSimpArgs false
set_option linter.unusedVariables false
set_option linter.unnecessarySimpa false
set_option linter.deprecated false

namespace LoomE3.Poly12
open Generated
set_option maxHeartbeats 2000000

theorem modAdd (a b p : Nat) (ha : a < p) (hb : b < p) :
    program.value 32 [.nat a,.nat b,.nat p] = some (.nat ((a+b)%p)) := by
  rw [f_addmod_value,body_f_addmod]
  read
  simp only [add_nat, sub_nat, cmp_nat]
  by_cases h : a+b < p
  · simp [h,Nat.mod_eq_of_lt h]
  · have hh : a+b-p < p := by omega
    have hp : p ≤ a+b := by omega
    rw [Nat.mod_eq_sub_mod hp,Nat.mod_eq_of_lt hh]
    simp [h]

theorem modSub (a b p : Nat) (ha : a < p) (hb : b < p) :
    program.value 33 [.nat a,.nat b,.nat p] = some (.nat ((a+p-b)%p)) := by
  rw [f_submod_value,body_f_submod]
  read
  simp only [add_nat, sub_nat, cmp_nat]
  by_cases h : a < b
  · have hh : a+p-b < p := by omega
    simp [h,Nat.mod_eq_of_lt hh]
  · have hp : p ≤ a+p-b := by omega
    have hh : a+p-b-p < p := by omega
    rw [Nat.mod_eq_sub_mod hp,Nat.mod_eq_of_lt hh]
    simp [h]
    omega

theorem modMul (a b p : Nat) (ha : a < p) :
    program.value 34 [.nat a,.nat b,.nat p] = some (.nat ((a*b)%p)) := by
  induction b with
  | zero =>
    rw [f_mmul_value,body_f_mmul]
    read
    simp [cmp]
  | succ b ih =>
    rw [f_mmul_value,body_f_mmul]
    read
    simp only [cmp_nat, Nat.not_lt_zero, Nat.succ_ne_zero, ite_false, sub_nat, Nat.succ_sub_one, ih, Option.bind_some]
    rw [modAdd a ((a*b)%p) p ha (Nat.mod_lt _ (by omega))]
    rw [Nat.mul_succ, Nat.add_comm (a*b) a, Nat.add_mod]
    simp [Nat.mod_eq_of_lt ha]

end LoomE3.Poly12

namespace LoomE3.Poly12
open Generated
set_option maxHeartbeats 3000000
set_option linter.unusedSimpArgs false

def nl : List Nat → Value
  | [] => .empty
  | a::as => .tuple [.nat a,nl as]

theorem qNatEq (a b : Nat) :
    program.value 8 [.nat a,.nat b] = some (.nat (if a=b then 1 else 0)) := by
  rw [q_nat_eq_value,body_q_nat_eq]
  read
  simp only [primEvent]
  rw [q_order_eq_value,body_q_order_eq]
  by_cases h : a<b
  · simp [orderOf,h,firstMatch,fitHead,Pattern.fit,Value.empty,ev,order,show a≠b by omega]
  · by_cases h' : a=b
    · simp [orderOf,h,h',firstMatch,fitHead,Pattern.fit,Value.empty,ev,order]
    · simp [orderOf,h,h',firstMatch,fitHead,Pattern.fit,Value.empty,ev,order]

theorem qNE00 : program.value 8 [.nat 0,.nat 0] = some (.nat 1) := qNatEq 0 0
theorem qNE20 : program.value 8 [.nat 2,.nat 0] = some (.nat 0) := qNatEq 2 0

theorem zeros (k : Nat) : program.value 30 [.nat k] = some (nl (List.replicate k 0)) := by
  induction k with
  | zero => rw [f_zeros_value,body_f_zeros]; read; rfl
  | succ k ih =>
    rw [f_zeros_value,body_f_zeros]
    read
    simp [cmp_nat, sub_nat,ih,nl,List.replicate_succ]

theorem lastNat (a : Nat) (as : List Nat) :
    program.value 14 [nl (a::as)] = some (.nat ((a::as).getLastD 0)) := by
  induction as generalizing a with
  | nil =>
    rw [f_top_value,body_f_top]; read
    simp [nl,Value.empty,getEvent,lengthEvent,qNE00,cmp_nat]
  | cons b bs ih =>
    rw [f_top_value,body_f_top]; read
    simp [nl,getEvent,lengthEvent,qNE20,cmp_nat]
    simpa [nl] using ih b

theorem nzNat (as : List Nat) :
    program.value 31 [nl as] = some (.nat (if as.all (· == 0) then 0 else 1)) := by
  induction as with
  | nil =>
    rw [f_nz_value,body_f_nz]; read
    simp [nl,Value.empty,lengthEvent,qNE00,cmp_nat]
  | cons a as ih =>
    rw [f_nz_value,body_f_nz]; read
    simp only [nl,lengthEvent,List.length_cons,List.length_nil,Nat.reduceAdd,qNE20,Option.bind_some,cmp_nat]
    simp [getEvent,cmp_nat,ih,qNE20]
    by_cases h : a=0 <;> simp [h]

/-- Explicit low coefficients, old k-cell remainder and implicit high monic coefficient. -/
def stepN (p t c : Nat) : List Nat → List Nat → List Nat
  | a::as,b::bs => ((c+p-(t*b)%p)%p)::stepN p t a as bs
  | _,_ => []

theorem stepN_len (p t c : Nat) (r d : List Nat) (hl : r.length=d.length) :
    (stepN p t c r d).length=d.length := by
  induction d generalizing r c with
  | nil => cases r <;> simp_all [stepN]
  | cons b ds ih =>
    cases r with
    | nil => simp at hl
    | cons a rs => simp_all [stepN]

theorem stepN_res (p t c : Nat) (hp : 0<p) (r d : List Nat) :
    ∀ x ∈ stepN p t c r d, x<p := by
  induction d generalizing r c with
  | nil => cases r <;> simp [stepN]
  | cons b ds ih =>
    cases r with
    | nil => simp [stepN]
    | cons a rs =>
      intro x hx
      simp only [stepN,List.mem_cons] at hx
      rcases hx with rfl | hx
      · exact Nat.mod_lt _ hp
      · exact ih a rs x hx

theorem stepVal (p t c : Nat) (ht : t<p) (hc : c<p) (r d : List Nat)
    (hl : r.length=d.length) (hr : ∀ x ∈ r,x<p) :
    program.value 35 [nl r,nl d,.nat t,.nat c,.nat p] =
      some (nl (stepN p t c r d)) := by
  induction d generalizing r c with
  | nil =>
    rw [f_step_value,body_f_step]; read
    simp [nl,Value.empty,lengthEvent,qNE00,cmp_nat,stepN]
  | cons b ds ih =>
    cases r with
    | nil => simp at hl
    | cons a rs =>
      have ha : a<p := hr a (by simp)
      have hrs : ∀ x ∈ rs,x<p := fun x hx => hr x (by simp [hx])
      have hl' : rs.length=ds.length := by simpa using hl
      rw [f_step_value,body_f_step]; read
      simp only [nl,lengthEvent,List.length_cons,List.length_nil,Nat.reduceAdd,qNE20,Option.bind_some,cmp_nat]
      simp only [getEvent, List.getElem?_cons_zero, List.getElem?_cons_succ, Option.getD_some, Option.bind_some, modMul _ _ _ ht,
        modSub _ _ _ hc (Nat.mod_lt _ (by omega)), ih a ha rs hl' hrs, stepN, nl]
      rfl

def remN (p : Nat) (d : List Nat) : List Nat → List Nat
  | [] => List.replicate d.length 0
  | c::cs =>
    let r := remN p d cs
    stepN p (r.getLastD 0) c r d

theorem remN_len (p : Nat) (d f : List Nat) : (remN p d f).length=d.length := by
  induction f with
  | nil => simp [remN]
  | cons c cs ih => exact stepN_len _ _ _ _ _ ih

theorem remN_res (p : Nat) (hp : 0<p) (d f : List Nat) :
    ∀ x ∈ remN p d f,x<p := by
  cases f with
  | nil => simp [remN,hp,List.mem_replicate]
  | cons c cs => exact stepN_res p _ c hp _ _

theorem lastMem (a : Nat) (as : List Nat) : (a::as).getLastD 0 ∈ a::as := by
  induction as generalizing a with
  | nil => simp
  | cons b bs ih => exact List.mem_cons_of_mem a (ih b)

theorem remVal (p : Nat) (hp : 0<p) (d f : List Nat) (hd : d≠[]) (hf : ∀ x ∈ f,x<p) :
    program.value 36 [nl f,nl d,.nat p,.nat d.length] = some (nl (remN p d f)) := by
  induction f with
  | nil =>
    rw [f_fieldrem_value,body_f_fieldrem];read
    simp [nl,Value.empty,lengthEvent,qNE00,cmp_nat,zeros,remN]
  | cons c cs ih =>
    have hc : c<p := hf c (by simp)
    have hcs : ∀ x ∈ cs,x<p := fun x hx => hf x (by simp [hx])
    generalize hR : remN p d cs = r at *
    have hl : r.length=d.length := hR ▸ remN_len p d cs
    have hr : ∀ x ∈ r,x<p := hR ▸ remN_res p hp d cs
    cases r with
    | nil => simp at hl; exact False.elim (hd (List.length_eq_zero_iff.1 hl.symm))
    | cons a rs =>
      have ht : (a::rs).getLastD 0 < p := hr _ (lastMem a rs)
      have htval := lastNat a rs
      have hsval := stepVal p _ _ ht hc _ _ hl hr
      change program.value 14 [Value.tuple [.nat a,nl rs]] = _ at htval
      change program.value 35 [Value.tuple [.nat a,nl rs],nl d,.nat ((a::rs).getLastD 0),.nat c,.nat p] = _ at hsval
      rw [f_fieldrem_value,body_f_fieldrem]; read
      simp only [nl,lengthEvent,List.length_cons,List.length_nil,Nat.reduceAdd,qNE20,Option.bind_some,cmp_nat]
      simp only [getEvent,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.getD_some,Option.bind_some,ih hcs,htval,hsval,remN,hR,nl]
      rfl
end LoomE3.Poly12

namespace LoomE3.Poly12
open Generated
set_option maxHeartbeats 4000000
set_option linter.unusedSimpArgs false

theorem bridge (a : Value) : program.value 50 [a] = some a := by
  rw [f_bridge_value,body_f_bridge]; read

theorem qNatEq_all (a b : Value) :
    program.value 8 [a,b] = some (.nat (match a,b with | .nat m,.nat n => if m=n then 1 else 0 | _,_=>0)) := by
  cases a <;> cases b
  case nat.nat m n => exact qNatEq m n
  all_goals
    rw [q_nat_eq_value,body_q_nat_eq];read
    simp [primEvent,q_order_eq_value,body_q_order_eq,firstMatch,fitHead,Pattern.fit,Value.none,option,order,Value.empty,ev]

theorem isNatVal (a : Value) : program.value 9 [a] = some (.nat (match a with | .nat _ => 1 | _=>0)) := by
  rw [q_isnat_value,body_q_isnat];read
  rw [qNatEq_all]; cases a <;> simp

theorem primeVal (p : Nat) :
    program.value 22 [.nat p] = some (.nat (if p=2 ∨ p=3 ∨ p=5 ∨ p=7 then 1 else 0)) := by
  rw [f_prime_value,body_f_prime]
  read
  simp only [bridge,Option.bind_some,add_nat,cmp_nat]
  by_cases h₂ : p=2
  · simp [h₂,bridge,cmp_nat]
  by_cases h₃ : p=3
  · simp [h₃,bridge,cmp_nat]
  by_cases h₅ : p=5
  · simp [h₅,bridge,cmp_nat]
  by_cases h₇ : p=7
  · simp [h₇,bridge,cmp_nat]
  simp [h₂,h₃,h₅,h₇,bridge,cmp_nat]

theorem nlistEq (xs ys : List Nat) :
    program.value 27 [nl xs,nl ys] = some (.nat (if xs=ys then 1 else 0)) := by
  induction xs generalizing ys with
  | nil =>
    cases ys <;> rw [f_nlist_eq_value,body_f_nlist_eq] <;> read <;>
      simp [nl,Value.empty,lengthEvent,qNE00,qNE20,cmp_nat]
  | cons a as ih =>
    cases ys with
    | nil =>
      rw [f_nlist_eq_value,body_f_nlist_eq];read
      simp [nl,Value.empty,lengthEvent,qNE00,qNE20,cmp_nat]
    | cons b bs =>
      rw [f_nlist_eq_value,body_f_nlist_eq];read
      simp [nl,lengthEvent,qNE20,cmp_nat,getEvent,qNatEq,ih]
      by_cases h : a=b <;> simp [h]

theorem resValid (xs : List Nat) (p : Nat) :
    program.value 28 [nl xs,.nat p] =
      some (.nat (if ∀ x ∈ xs,x<p then 1 else 0)) := by
  induction xs with
  | nil =>
    rw [f_resvalid_value,body_f_resvalid];read
    simp [nl,Value.empty,lengthEvent,qNE00,qNE20,cmp_nat]
  | cons a as ih =>
    have q22 : program.value 8 [.nat 2,.nat 2] = some (.nat 1) := qNatEq 2 2
    rw [f_resvalid_value,body_f_resvalid];read
    simp [nl,lengthEvent,qNE20,q22,getEvent,cmp_nat,bridge,ih]
    by_cases h : a<p
    · simp [h,bridge,cmp_nat] <;> split <;> simp_all [bridge,cmp_nat]
    · simp [h,bridge,cmp_nat] <;> split <;> simp_all [bridge,cmp_nat]

def vl : List Value → Value
  | [] => .empty
  | a::as => .tuple [a,vl as]

theorem lenVal (xs : List Value) :
    program.value 13 [vl xs] = some (.nat xs.length) := by
  induction xs with
  | nil =>
    rw [f_len_value,body_f_len];read
    simp [vl,Value.empty,lengthEvent,qNE00,cmp_nat]
  | cons a as ih =>
    rw [f_len_value,body_f_len];read
    simp [vl,lengthEvent,qNE20,cmp_nat,getEvent,ih,primEvent,Nat.add_comm]

theorem ev_cas {call env s c j e} : ev call env (.cas s c j e) = (ev call env e).bind fun v => some (.case c j v) := by rw [ev]
theorem natpoly (xs : List Nat) :
    program.value 29 [nl xs] = some (vl (xs.map fun n=> .case ⟨"zrow",2⟩ 0 (.nat n))) := by
  induction xs with
  | nil =>
    rw [f_natpoly_value,body_f_natpoly];read
    simp [nl,vl,Value.empty,lengthEvent,qNE00,cmp_nat]
  | cons a as ih =>
    rw [f_natpoly_value,body_f_natpoly]
    simp only [ev_on,ev_cmp,ev_prim,ev_cas,ev_loc,ev_lit,ev_len,ev_get,ev_call,ev_tup,evs,evArms,Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ]
    simp [nl,vl,lengthEvent,qNE20,cmp_nat,getEvent,ih,onCase,primEvent,orderOf,order,Value.empty]
end LoomE3.Poly12

namespace LoomE3.Poly12
open Generated
set_option maxRecDepth 10000
set_option maxHeartbeats 12000000

inductive ZRow where
  | pos : Nat → ZRow
  | neg : Nat → ZRow
  deriving DecidableEq
def zval : ZRow → Value
  | .pos n => .case ⟨"zrow",2⟩ 0 (.nat n)
  | .neg n => .case ⟨"zrow",2⟩ 1 (.nat n)
def zint : ZRow → Int
  | .pos n => Int.ofNat n
  | .neg n => - (Int.ofNat n + 1)
def zsize : ZRow → Nat
  | .pos n => n
  | .neg n => n+1
def zmixed (x y : Nat) : ZRow := if x ≤ y then .neg (y-x) else .pos (x-y-1)
def zadd : ZRow → ZRow → ZRow
  | .pos x, .pos y => .pos (x+y)
  | .pos x, .neg y => zmixed x y
  | .neg x, .pos y => zmixed y x
  | .neg x, .neg y => .neg (x+y+1)

theorem zmixed_math (x y : Nat) : zint (zmixed x y) = Int.ofNat x - (Int.ofNat y+1) := by
  unfold zmixed
  split <;> simp [zint] <;> omega

theorem zadd_math (a b : ZRow) : zint (zadd a b) = zint a + zint b := by
  cases a <;> cases b <;> simp only [zadd,zmixed_math] <;> simp [zint] <;> omega

theorem sizeVal (a : ZRow) : program.value 0 [zval a] = some (.nat (zsize a)) := by
  cases a <;> rw [size_value,body_size] <;> simp [zval,zsize,ev,evArms,evElse,evs,add_nat]

theorem mixedVal (x y : Nat) : program.value 1 [.nat x,.nat y] = some (zval (zmixed x y)) := by
  rw [mixed_value,body_mixed]
  read
  simp only [cmp_nat]
  by_cases h : x < y
  · simp [h,zmixed,Nat.le_of_lt h,zval,ev,evArms,evs,sub_nat]
  · by_cases k : x = y
    · subst y; simp [zmixed,zval,ev,evArms,evs,sub_nat]
    · have hh : ¬ x ≤ y := by omega
      simp [h,k,hh,zmixed,zval,ev,evArms,evs,sub_nat]

theorem addVal (a b : ZRow) : program.value 2 [zval a,zval b] = some (zval (zadd a b)) := by
  cases a <;> cases b <;> rw [add_value,body_add] <;>
    simp [zval,zadd,ev,evArms,evElse,evs,add_nat,mixedVal]

def ofInt : Int → ZRow
  | .ofNat n => .pos n
  | .negSucc n => .neg n

def z (i : Int) : Value := zval (ofInt i)

@[simp] theorem zint_ofInt (i : Int) : zint (ofInt i) = i := by
  cases i <;> rfl

@[simp] theorem ofInt_zint (a : ZRow) : ofInt (zint a) = a := by
  cases a <;> rfl

theorem addIntVal (i j : Int) : program.value 2 [z i,z j] = some (z (i+j)) := by
  have h : zint (zadd (ofInt i) (ofInt j))=i+j := by simp [zadd_math]
  rw [z,z,addVal,← h,z,ofInt_zint]

theorem sizeIntVal (i : Int) : program.value 0 [z i] = some (.nat i.natAbs) := by
  cases i <;> simp [z,ofInt,sizeVal,zsize,Int.natAbs]

end LoomE3.Poly12

namespace LoomE3.Poly12
open Generated
set_option maxRecDepth 10000
set_option maxHeartbeats 12000000

/-- Totalized model only at step=0, no Loom source claim there. -/
def ladderN (n step w : Nat) : Nat × Nat :=
  if h0 : step = 0 then (0,n)
  else if h : step ≤ n then
    let v := ladderN n (step+step) (w+w)
    if step ≤ v.2 then (v.1+w,v.2-step) else v
  else (0,n)
termination_by n+1-step
decreasing_by omega

/-- The weighting and remainder invariants prove the doubling algorithm
    without relying on machine overflow or actual execution fuel. -/
theorem ladder_invariant (n step w : Nat) (hs : 0 < step) :
    ∃ q, n = q*step + (ladderN n step w).2 ∧
      (ladderN n step w).1 = q*w ∧ (ladderN n step w).2 < step := by
  rw [ladderN]
  simp only [show step ≠ 0 by omega, dite_false]
  split
  · rename_i h
    rcases ladder_invariant n (step+step) (w+w) (by omega) with ⟨q,hq,hv,hr⟩
    split
    · rename_i htake
      refine ⟨q+q+1, ?_, ?_, ?_⟩
      · simp only [Nat.add_mul, Nat.one_mul]
        rw [Nat.mul_add] at hq
        omega
      · simp only [Nat.add_mul, Nat.one_mul]
        rw [hv, Nat.mul_add]
      · simp only []; omega
    · rename_i htake
      refine ⟨q+q, ?_, ?_, ?_⟩
      · simpa [Nat.mul_add, Nat.add_mul] using hq
      · simpa [Nat.mul_add, Nat.add_mul] using hv
      · omega
  · rename_i h
    exact ⟨0,by simp,by simp,by simpa using Nat.lt_of_not_ge h⟩
termination_by n+1-step
decreasing_by omega

theorem ladder_remainder (n step w : Nat) (hs : 0 < step) :
    (ladderN n step w).2 = n%step := by
  rcases ladder_invariant n step w hs with ⟨q,hq,_,hr⟩
  calc
    _ = (ladderN n step w).2 % step := (Nat.mod_eq_of_lt hr).symm
    _ = n%step := by
      have he : n%step = (q*step + (ladderN n step w).2)%step := congrArg (fun x => x % step) hq
      rw [he]
      simp [Nat.add_mod,Nat.mul_mod]

theorem ladder_product (n w : Nat) : (ladderN n 1 w).1 = n*w := by
  rcases ladder_invariant n 1 w (by decide) with ⟨q,hq,hv,hr⟩
  have h : q=n := by simp at hq; omega
  simpa [h] using hv

def pairVal (v : Nat × Nat) : Value := .tuple [.nat v.1,.nat v.2]

theorem ladderVal (n step w : Nat) (hs : 0<step) :
    program.value 4 [.nat n,.nat step,.nat w] = some (pairVal (ladderN n step w)) := by
  have unfold : ladderN n step w =
      if step ≤ n then
        let v := ladderN n (step+step) (w+w)
        if step ≤ v.2 then (v.1+w,v.2-step) else v
      else (0,n) := by
    rw [ladderN]
    simp [show step ≠ 0 by omega]
  rw [ladder_value,body_ladder]
  read
  simp only [cmp_nat,add_nat]
  rw [unfold]
  by_cases h : step ≤ n
  · have r := ladderVal n (step+step) (w+w) (by omega)
    simp only [r,Option.bind_some,pairVal,get_first,get_second,sub_nat,add_nat,cmp_nat,h,if_true]
    have ho : step < n ∨ step = n := by omega
    rcases ho with hlt | heq <;>
      first | rw [if_pos hlt] | rw [if_neg (show ¬step<n by omega),if_pos heq]
    all_goals
      by_cases a : step < (ladderN n (step+step) (w+w)).2
      · simp only [if_pos a,if_pos (Nat.le_of_lt a)] <;> rfl
      · by_cases b : step = (ladderN n (step+step) (w+w)).2
        · simp only [if_neg a,if_pos b,if_pos (Nat.le_of_eq b)] <;> rfl
        · have c : ¬step ≤ (ladderN n (step+step) (w+w)).2 := by omega
          simp only [if_neg a,if_neg b,if_neg c] <;> rfl
  · have hh : ¬ step<n := by omega
    have he : ¬ step=n := by omega
    simp [hh,he,h,pairVal]
termination_by n+1-step
decreasing_by omega

theorem nmulVal (a b : Nat) : program.value 5 [.nat a,.nat b] = some (.nat (a*b)) := by
  rw [nmul_value,body_nmul]
  read
  simp only [cmp_nat]
  by_cases ha : a=0
  · simp [ha]
  · by_cases hb : b=0
    · simp [ha,hb]
    · have r := ladderVal b 1 a (by decide)
      simp [ha,hb,r,pairVal,get_first,Nat.mul_comm,ladder_product]

end LoomE3.Poly12

namespace LoomE3.Poly12
open Generated
set_option maxRecDepth 10000
set_option maxHeartbeats 12000000
def zorder (i j : Int) : Value :=
  .case order (if i < j then 0 else if i = j then 1 else 2) .empty
theorem cmpVal (a b : ZRow) : program.value 3 [zval a,zval b] = some (zorder (zint a) (zint b)) := by
  cases a with
  | pos a =>
    cases b with
    | pos b =>
      rw [cmp_value,body_cmp]
      simp [zval,ev,evArms,evElse,primEvent]
      change orderOf a b = zorder ((a : Int)) ((b : Int))
      unfold orderOf zorder
      by_cases h:a<b
      · rw [if_pos h,if_pos (show (a : Int) < (b : Int) by omega)]
      · rw [if_neg h,if_neg (show ¬ (a : Int) < (b : Int) by omega)]
        by_cases e:a=b
        · rw [if_pos e,if_pos (show (a : Int) = (b : Int) by omega)]
        · rw [if_neg e,if_neg (show ¬ (a : Int) = (b : Int) by omega)]
    | neg b =>
      rw [cmp_value,body_cmp]
      simp [zval,ev,evArms,evElse]
      change Value.case order 2 .empty = zorder ((a : Int)) (-((b : Int)+1))
      unfold zorder
      rw [if_neg (show ¬ (a : Int) < -((b : Int)+1) by omega),
          if_neg (show ¬ (a : Int) = -((b : Int)+1) by omega)]
  | neg a =>
    cases b with
    | pos b =>
      rw [cmp_value,body_cmp]
      simp [zval,ev,evArms,evElse]
      change Value.case order 0 .empty = zorder (-((a : Int)+1)) ((b : Int))
      unfold zorder
      rw [if_pos (show -((a : Int)+1) < (b : Int) by omega)]
    | neg b =>
      rw [cmp_value,body_cmp]
      simp [zval,ev,evArms,evElse,primEvent]
      change orderOf b a = zorder (-((a : Int)+1)) (-((b : Int)+1))
      unfold orderOf zorder
      by_cases h:b<a
      · rw [if_pos h,if_pos (show -((a : Int)+1) < -((b : Int)+1) by omega)]
      · rw [if_neg h,if_neg (show ¬ -((a : Int)+1) < -((b : Int)+1) by omega)]
        by_cases e:b=a
        · rw [if_pos e,if_pos (show -((a : Int)+1) = -((b : Int)+1) by omega)]
        · rw [if_neg e,if_neg (show ¬ -((a : Int)+1) = -((b : Int)+1) by omega)]
theorem cmpIntVal (i j : Int) : program.value 3 [z i,z j] = some (zorder i j) := by
  simp [z,cmpVal]
def zmulmix (x y : Nat) : ZRow := if x=0 then .pos 0 else .neg (x*(y+1)-1)
def zmul : ZRow → ZRow → ZRow
  | .pos x,.pos y => .pos (x*y)
  | .pos x,.neg y => zmulmix x y
  | .neg x,.pos y => zmulmix y x
  | .neg x,.neg y => .pos ((x+1)*(y+1))
theorem zmulmix_math (x y : Nat) : zint (zmulmix x y) = Int.ofNat x * -(Int.ofNat y+1) := by
  unfold zmulmix
  split
  · simp_all [zint]
  · rename_i hx
    have h : 1 ≤ x*(y+1) := Nat.one_le_iff_ne_zero.mpr (Nat.mul_ne_zero hx (by omega))
    change -(Int.ofNat (x*(y+1)-1) + 1) = Int.ofNat x * -(Int.ofNat y+1)
    have hcast : Int.ofNat (x*(y+1)-1) + 1 = Int.ofNat (x*(y+1)) := by
      change ((x*(y+1)-1 : Nat) : Int) + ((1 : Nat) : Int) = _
      rw [← Int.natCast_add]
      congr 1
      omega
    rw [hcast,Int.mul_neg]
    simp
theorem zmul_math (a b : ZRow) : zint (zmul a b) = zint a * zint b := by
  cases a <;> cases b <;> simp only [zmul,zmulmix_math] <;> simp [zint,Int.mul_comm,Int.natCast_mul,Int.natCast_add,Int.neg_mul_neg]
theorem mulmixVal (x y : Nat) : program.value 6 [.nat x,.nat y] = some (zval (zmulmix x y)) := by
  rw [mulmix_value,body_mulmix]
  read
  simp only [cmp_nat,nmulVal,add_nat,sub_nat]
  by_cases h:x=0 <;> simp [h,zmulmix,zval,ev,evArms,evs,nmulVal,add_nat,sub_nat]
theorem mulVal (a b : ZRow) : program.value 7 [zval a,zval b] = some (zval (zmul a b)) := by
  cases a <;> cases b <;> rw [mul_value,body_mul] <;>
    simp [zval,zmul,ev,evArms,evElse,evs,nmulVal,mulmixVal,add_nat]
theorem mulIntVal (i j : Int) : program.value 7 [z i,z j] = some (z (i*j)) := by
  have h : zint (zmul (ofInt i) (ofInt j))=i*j := by simp [zmul_math]
  rw [z,z,mulVal,← h,z,ofInt_zint]
end LoomE3.Poly12

namespace LoomE3.Poly12
open Generated
set_option maxRecDepth 10000
set_option maxHeartbeats 12000000
theorem qRemLadder (n d : Nat) (hd:0<d) :
    program.value 10 [.nat n,.nat d] = some (.nat (ladderN n d 0).2) := by
  have unfold : ladderN n d 0 =
      if d ≤ n then
        let v := ladderN n (d+d) (0+0)
        if d ≤ v.2 then (v.1+0,v.2-d) else v
      else (0,n) := by
    rw [ladderN]
    simp [show d ≠ 0 by omega]
  rw [q_rem_value,body_q_rem]
  read
  simp only [cmp_nat,add_nat]
  rw [unfold]
  by_cases h:d≤n
  · have r := qRemLadder n (d+d) (by omega)
    simp only [r,Option.bind_some,sub_nat,cmp_nat,h,if_true,Nat.zero_add,Nat.add_zero]
    have ho : d<n ∨ d=n := by omega
    rcases ho with hlt|heq <;> first | rw [if_pos hlt] | rw [if_neg (show ¬d<n by omega),if_pos heq]
    all_goals
      by_cases a:d<(ladderN n (d+d) 0).2
      · simp only [if_pos a,if_pos (Nat.le_of_lt a)] <;> rfl
      · by_cases b:d=(ladderN n (d+d) 0).2
        · simp only [if_neg a,if_pos b,if_pos (Nat.le_of_eq b)] <;> rfl
        · have c:¬d≤(ladderN n (d+d) 0).2 := by omega
          simp only [if_neg a,if_neg b,if_neg c] <;> rfl
  · have hh:¬d<n := by omega
    have he:¬d=n := by omega
    simp [hh,he,h]
termination_by n+1-d
decreasing_by omega

theorem qRemVal (n d : Nat) (hd:0<d) : program.value 10 [.nat n,.nat d] = some (.nat (n%d)) := by
  rw [qRemLadder n d hd,ladder_remainder n d 0 hd]
end LoomE3.Poly12

namespace LoomE3.Poly12
open Generated
set_option maxRecDepth 10000
set_option maxHeartbeats 12000000

def remZ (a : ZRow) (p : Nat) : Nat :=
  match a with
  | .pos n => n%p
  | .neg n => if (n+1)%p=0 then 0 else p-(n+1)%p

theorem remZVal (a : ZRow) (p : Nat) (hp:0<p) :
    program.value 23 [zval a,.nat p] = some (.nat (remZ a p)) := by
  rw [f_remint_value,body_f_remint]
  read
  simp only [sizeVal,Option.bind_some,qRemVal _ p hp]
  cases a with
  | pos a => simp [zval,zsize,remZ,ev,evArms,evElse,onCase]
  | neg a =>
    simp [zval,zsize,remZ,ev,evArms,evElse,evs,onCase,cmp_nat,sub_nat,primEvent,orderOf]
    by_cases h:(a+1)%p=0 <;> simp [h]

theorem remZ_math (a : ZRow) (p : Nat) :
    remZ a p = (zint a % (p:Int)).toNat := by
  cases a with
  | pos n => rfl
  | neg n =>
    change (if (n+1)%p=0 then 0 else p-(n+1)%p) =
      ((- ((n:Int)+1)) % (p:Int)).toNat
    rw [Int.neg_emod,← Int.natCast_add_one]
    have he : (p:Int) ∣ ((n+1:Nat):Int) ↔ (n+1)%p=0 := by
      rw [Int.dvd_iff_emod_eq_zero]
      change (↑((n+1)%p) : Int) = 0 ↔ (n+1)%p=0
      exact Int.ofNat_eq_zero
    by_cases h:(n+1)%p=0
    · rw [if_pos h,if_pos (he.mpr h)]
      rfl
    · rw [if_neg h,if_neg (fun hh => h (he.mp hh)),← Int.natCast_emod]
      change p-(n+1)%p = ((p:Int) - (↑((n+1)%p):Int)).toNat
      exact (Int.toNat_sub p ((n+1)%p)).symm
theorem remIntVal (a:Int) (p:Nat) (hp:0<p) :
    program.value 23 [z a,.nat p] = some (.nat ((a % Int.ofNat p).toNat)) := by
  rw [z,remZVal _ p hp,remZ_math,zint_ofInt]
  rfl
end LoomE3.Poly12

namespace LoomE3.Poly12.IntList
open Generated LoomE3.Poly12
set_option maxHeartbeats 4000000
set_option linter.unusedSimpArgs false

def z (i : Int) : Value := match i with
  | .ofNat n => .case ⟨"zrow",2⟩ 0 (.nat n)
  | .negSucc n => .case ⟨"zrow",2⟩ 1 (.nat n)
def pl (xs : List Int) : Value := vl (xs.map z)

/- Each hypothesis is one named earlier arithmetic function only. They are kept explicit
until that function's source semantics is separately established. -/
variable (hSize : ∀ a : Int, program.value 0 [z a] = some (.nat a.natAbs))
variable (hAdd : ∀ a b : Int, program.value 2 [z a,z b] = some (z (a+b)))
variable (hMul : ∀ a b : Int, program.value 7 [z a,z b] = some (z (a*b)))

theorem pl_cons (a : Int) (as : List Int) : pl (a::as) = .tuple [z a,pl as] := rfl

include hSize in
theorem consVal (a : Int) (as : List Int) :
    program.value 16 [z a,pl as] = some (pl (consP a as)) := by
  cases as with
  | nil =>
    rw [f_cons_value,body_f_cons];read
    simp [pl,vl,Value.empty,lengthEvent,qNE00,cmp_nat,bridge,hSize,consP]
    by_cases h : a=0
    · simp [h,bridge,cmp_nat,vl,Value.empty]
    · have hn : a.natAbs ≠ 0 := by omega
      simp [h,hn,bridge,cmp_nat,vl,Value.empty]
  | cons b bs =>
    rw [f_cons_value,body_f_cons];read
    simp [pl_cons,lengthEvent,qNE20,cmp_nat,bridge,consP]

include hSize hAdd in
theorem addVal (as bs : List Int) :
    program.value 17 [pl as,pl bs] = some (pl (addP as bs)) := by
  induction as generalizing bs with
  | nil =>
    rw [f_add_value,body_f_add];read
    simp [pl,vl,Value.empty,lengthEvent,qNE00,cmp_nat,addP]
  | cons a as ih =>
    cases bs with
    | nil =>
      rw [f_add_value,body_f_add];read
      simp [pl_cons,pl,vl,Value.empty,lengthEvent,qNE00,qNE20,cmp_nat,addP]
    | cons b bs =>
      rw [f_add_value,body_f_add];read
      simp only [pl_cons,lengthEvent,List.length_cons,List.length_nil,Nat.reduceAdd,qNE20,Option.bind_some,cmp_nat,getEvent,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.getD_some,hAdd]
      simp [ih,consVal hSize,addP]

include hSize hMul in
theorem scaleVal (as : List Int) (b : Int) :
    program.value 18 [pl as,z b] = some (pl (scaleP b as)) := by
  induction as with
  | nil =>
    rw [f_scale_value,body_f_scale];read
    simp [pl,vl,Value.empty,lengthEvent,qNE00,cmp_nat,scaleP]
  | cons a as ih =>
    rw [f_scale_value,body_f_scale];read
    simp only [pl_cons,lengthEvent,List.length_cons,List.length_nil,Nat.reduceAdd,qNE20,Option.bind_some,cmp_nat,getEvent,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.getD_some,hSize,hMul,bridge,ih]
    by_cases h : b=0
    · simp [h,scaleP,pl,vl,Value.empty,bridge,cmp_nat]
    · have hn : b.natAbs ≠ 0 := by omega
      simp [h,hn,scaleP,pl_cons,bridge,cmp_nat]

include hSize hAdd hMul in
theorem mulVal (as bs : List Int) :
    program.value 19 [pl as,pl bs] = some (pl (mulP as bs)) := by
  induction as generalizing bs with
  | nil =>
    rw [f_mul_value,body_f_mul];read
    simp [pl,vl,Value.empty,lengthEvent,qNE00,cmp_nat,mulP]
  | cons a as ih =>
    cases bs with
    | nil =>
      rw [f_mul_value,body_f_mul];read
      simp [pl_cons,pl,vl,Value.empty,lengthEvent,qNE00,qNE20,cmp_nat,mulP]
    | cons b bs =>
      rw [f_mul_value,body_f_mul]
      simp only [ev_loc, ev_lit,ev_cas,ev_let,ev_call,ev_tup,ev_prim,ev_len,ev_get,ev_onLoc,ev_onCall,ev_cmp,evs,evArms,Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ]
      have hm := ih (b::bs)
      have hs := scaleVal hSize hMul (b::bs) a
      rw [pl_cons] at hm hs
      simp only [pl_cons,lengthEvent,List.length_cons,List.length_nil,Nat.reduceAdd,qNE20,Option.bind_some,cmp_nat,getEvent,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.getD_some,hm,hs]
      have hz : Value.case ⟨"zrow",2⟩ 0 (.nat 0) = z 0 := rfl
      rw [hz]
      simp [consVal hSize,addVal hSize hAdd,mulP]

include hSize hAdd hMul in
theorem shiftVal (as : List Int) :
    program.value 21 [pl as] = some (pl (shiftP as)) := by
  induction as with
  | nil =>
    rw [f_shift_value,body_f_shift];read
    simp [pl,vl,Value.empty,lengthEvent,qNE00,cmp_nat,shiftP]
  | cons a as ih =>
    rw [f_shift_value,body_f_shift]
    simp only [ev_loc, ev_lit,ev_cas,ev_let,ev_call,ev_tup,ev_prim,ev_len,ev_get,ev_onLoc,ev_onCall,ev_cmp,evs,evArms,Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ]
    simp only [pl_cons,lengthEvent,List.length_cons,List.length_nil,Nat.reduceAdd,qNE20,Option.bind_some,cmp_nat,getEvent,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.getD_some,ih]
    have h1 : Value.tuple [Value.case ⟨"zrow",2⟩ 0 (.nat 1),Value.tuple [Value.case ⟨"zrow",2⟩ 0 (.nat 1),Value.tuple []]] = pl [1,1] := rfl
    rw [h1]
    have he : Value.tuple [] = pl [] := rfl
    rw [he]
    simp [consVal hSize,mulVal hSize hAdd hMul,addVal hSize hAdd,shiftP]

theorem topVal (a : Int) (as : List Int) :
    program.value 14 [pl (a::as)] = some (z ((a::as).getLastD 0)) := by
  induction as generalizing a with
  | nil =>
    rw [f_top_value,body_f_top];read
    simp [pl_cons,pl,vl,Value.empty,getEvent,lengthEvent,qNE00,cmp_nat]
  | cons b bs ih =>
    rw [f_top_value,body_f_top];read
    simp [pl_cons,getEvent,lengthEvent,qNE20,cmp_nat]
    simpa [pl_cons] using ih b

variable (hCmp : ∀ a b : Int, program.value 3 [z a,z b] =
  some (.case order (if a<b then 0 else if a=b then 1 else 2) .empty))

include hCmp in
theorem zEq (a b : Int) :
    ((program.value 3 [z a,z b]).bind fun w=>program.value 51 [w]) =
      some (.nat (if a=b then 1 else 0)) := by
  rw [hCmp]
  by_cases h : a=b
  · subst b; simp [q_order_eq_value,body_q_order_eq,firstMatch,fitHead,Pattern.fit,Value.empty,ev,order]
  · simp only [h,ite_false,Option.bind_some]
    split <;> simp [q_order_eq_value,body_q_order_eq,firstMatch,fitHead,Pattern.fit,Value.empty,ev,order]

end LoomE3.Poly12.IntList

namespace LoomE3.Poly12.IntList
open Generated
theorem sameZ (a : Int) : z a = LoomE3.Poly12.z a := by cases a <;> rfl
theorem sizeLaw (a : Int) : program.value 0 [z a] = some (.nat a.natAbs) := by rw [sameZ]; exact sizeIntVal a
theorem addLaw (a b : Int) : program.value 2 [z a,z b] = some (z (a+b)) := by rw [sameZ,sameZ,sameZ]; exact addIntVal a b
theorem mulLaw (a b : Int) : program.value 7 [z a,z b] = some (z (a*b)) := by rw [sameZ,sameZ,sameZ]; exact mulIntVal a b
theorem cmpLaw (a b : Int) : program.value 3 [z a,z b] =
    some (.case order (if a<b then 0 else if a=b then 1 else 2) .empty) := by
  rw [sameZ,sameZ]; exact cmpIntVal a b

theorem actualMul (as bs : List Int) :
    program.value 19 [pl as,pl bs] = some (pl (mulP as bs)) := mulVal sizeLaw addLaw mulLaw as bs

theorem actualShift (as : List Int) :
    program.value 21 [pl as] = some (pl (shiftP as)) := shiftVal sizeLaw addLaw mulLaw as

end LoomE3.Poly12.IntList

namespace LoomE3.Poly12.IntList
open Generated LoomE3.Poly12
set_option maxHeartbeats 5000000
set_option linter.unusedSimpArgs false

def decZ : Value → Option Int
  | .case c j (.nat n) =>
    if c=⟨"zrow",2⟩ then
      if j=0 then some (.ofNat n) else if j=1 then some (.negSucc n) else none
    else none
  | _ => none

theorem decZ_exact (v : Value) (i : Int) : decZ v = some i ↔ v = z i := by
  constructor
  · intro h
    cases v with
    | nat => contradiction
    | tuple => contradiction
    | case c j w =>
      cases w with
      | tuple _ => contradiction
      | case _ _ _ => contradiction
      | nat n =>
        by_cases hc : c=⟨"zrow",2⟩
        · subst c
          by_cases h0:j=0
          · subst j; simp [decZ] at h; subst i; rfl
          · by_cases h1:j=1
            · subst j; simp [decZ] at h; subst i; rfl
            · simp [decZ,h0,h1,Ne.symm h0,Ne.symm h1] at h
        · simp [decZ,hc] at h
  · rintro rfl; cases i <;> simp [z,decZ]

theorem isIntVal (v : Value) :
    program.value 52 [v] = some (.nat (if (decZ v).isSome then 1 else 0)) := by
  rw [q_isint_value,body_q_isint]
  cases v with
  | nat n => simp [firstMatch,fitHead,Pattern.fit,ev,decZ]
  | tuple vs => simp [firstMatch,fitHead,Pattern.fit,ev,decZ]
  | case c j w =>
    by_cases hc : c=⟨"zrow",2⟩
    · subst c
      by_cases h0 : j=0
      · subst j
        simp [firstMatch,fitHead,Pattern.fit,ev,evs,isNatVal]
        cases w <;> simp [decZ]
      · by_cases h1 : j=1
        · subst j
          simp [firstMatch,fitHead,Pattern.fit,ev,evs,isNatVal]
          cases w <;> simp [decZ]
        · cases w <;> simp [firstMatch,fitHead,Pattern.fit,ev,decZ,h0,h1,Ne.symm h0,Ne.symm h1]
    · have hc' : (⟨"zrow",2⟩ : Choice) ≠ c := Ne.symm hc
      cases w <;> simp [firstMatch,fitHead,Pattern.fit,ev,decZ,hc,hc']

theorem zIsInt (a : Int) : program.value 52 [z a] = some (.nat 1) := by
  rw [isIntVal,(decZ_exact _ _).2 rfl];rfl

def Canon (as : List Int) : Prop := as=[] ∨ as.getLastD 0 ≠ 0
instance (as : List Int) : Decidable (Canon as) := inferInstanceAs (Decidable (as=[] ∨ as.getLastD 0 ≠ 0))

theorem canon_cons_nonempty (a b : Int) (bs : List Int) : Canon (a::b::bs) ↔ Canon (b::bs) := by
  simp [Canon]

theorem validTyped (as : List Int) :
    program.value 12 [pl as] = some (.nat (if Canon as then 1 else 0)) := by
  classical
  induction as with
  | nil =>
    rw [f_valid_value,body_f_valid];read
    simp [pl,vl,Value.empty,lengthEvent,qNE00,cmp_nat,Canon]
  | cons a as ih =>
    have hSize : program.value 0 [z a] = some (.nat a.natAbs) := by
      have h : z a = LoomE3.Poly12.z a := by cases a <;> rfl
      rw [h]; exact sizeIntVal a
    have q22 : program.value 8 [.nat 2,.nat 2] = some (.nat 1) := qNatEq 2 2
    cases as with
    | nil =>
      change program.value 12 [Value.tuple []] = _ at ih
      rw [f_valid_value,body_f_valid];read
      simp [pl_cons,pl,vl,Value.empty,lengthEvent,qNE20,qNE00,q22,cmp_nat,getEvent,zIsInt,hSize,ih,Canon,bridge]
      by_cases h:a=0
      · simp [h,bridge,cmp_nat]
      · have hn : a.natAbs ≠ 0 := by omega
        simp [h,hn,bridge,cmp_nat]
    | cons b bs =>
      rw [f_valid_value,body_f_valid];read
      simp only [pl_cons,lengthEvent,List.length_cons,List.length_nil,Nat.reduceAdd,qNE20,q22,Option.bind_some,cmp_nat,getEvent,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.getD_some,zIsInt,hSize]
      have hih := ih
      rw [pl_cons] at hih
      simp only [canon_cons_nonempty]
      by_cases h:Canon (b::bs) <;> simp_all [bridge,cmp_nat]

end LoomE3.Poly12.IntList

namespace LoomE3.Poly12.IntList
open Generated LoomE3.Poly12
set_option linter.unusedSimpArgs false
set_option maxHeartbeats 6000000

def emptyV : Value → Bool
  | .tuple [] => true
  | _ => false

theorem valid_pair (a t : Value) :
    program.value 12 [.tuple [a,t]] =
    if (decZ a).isSome then
      (program.value 12 [t]).bind fun w => cmp w (.nat 1) (some (.nat 0))
        (if emptyV t then (program.value 0 [a]).bind fun w =>
          cmp w (.nat 0) (some (.nat 1)) (some (.nat 0)) (some (.nat 1))
         else some (.nat 1)) (some (.nat 0))
    else some (.nat 0) := by
  rw [f_valid_value,body_f_valid];read
  simp [lengthEvent,getEvent,qNatEq,isIntVal,cmp_nat,bridge]
  cases h:decZ a <;> simp [h,cmp_nat]
  cases t with
  | nat n => simp [lengthEvent,qNatEq_all,emptyV,cmp_nat,Value.none]
  | case c j w => simp [lengthEvent,qNatEq_all,emptyV,cmp_nat,Value.none]
  | tuple vs =>
    cases vs with
    | nil =>
      simp [lengthEvent,qNatEq,emptyV,cmp_nat,bridge]
      cases program.value 0 [a] <;> simp [cmp,bridge]
      rename_i v
      cases v <;> simp [cmp,bridge,Value.none,option]
      rename_i n
      by_cases hn:n=0 <;> simp [hn,bridge,cmp]
    | cons b bs => simp [lengthEvent,qNatEq,emptyV,cmp_nat]

theorem valid_other (v : Value) (h0 : v ≠ .tuple []) (h2 : ∀ a t, v ≠ .tuple [a,t]) :
    program.value 12 [v] = some (.nat 0) := by
  rw [f_valid_value,body_f_valid];read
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

theorem pair_tail_yes {a t : Value} (h : program.value 12 [.tuple [a,t]] = some (.nat 1)) :
    (∃ i, a=z i) ∧ program.value 12 [t] = some (.nat 1) := by
  rw [valid_pair] at h
  cases hz : decZ a with
  | none => simp [hz] at h
  | some i =>
    refine ⟨⟨i,(decZ_exact a i).1 hz⟩,?_⟩
    simp only [hz,Option.isSome_some,ite_true] at h
    cases hw : program.value 12 [t] with
    | none => simp [hw] at h
    | some w =>
      rw [hw] at h
      cases w <;> simp [cmp,Value.none] at h
      rename_i n
      by_cases hn:n=1
      · subst n; rfl
      · simp [hn] at h

/-- The arbitrary input success guard extracts the SAME canonical linked representation.
Recursion descends through strict Value.sizeOf; finite malformed values cannot spoof the tail. -/
theorem valid_extract (v : Value) (h : program.value 12 [v] = some (.nat 1)) :
    ∃ as : List Int, v=pl as ∧ Canon as := by
  by_cases h0 : v=.tuple []
  · exact ⟨[],h0,Or.inl rfl⟩
  by_cases h2 : ∃ a t, v=.tuple [a,t]
  · obtain ⟨a,t,rfl⟩ := h2
    obtain ⟨⟨i,rfl⟩,ht⟩ := pair_tail_yes h
    obtain ⟨as,rfl,_⟩ := valid_extract t ht
    refine ⟨i::as,rfl,?_⟩
    have hv := validTyped (i::as)
    change program.value 12 [.tuple [z i,pl as]] = _ at hv
    rw [h] at hv
    by_cases hc : Canon (i::as)
    · exact hc
    · simp [hc] at hv
  · have he : program.value 12 [v] = some (.nat 0) := valid_other v h0 (by
      intro a t ha; exact h2 ⟨a,t,ha⟩)
    rw [h] at he
    cases he
termination_by sizeOf v
decreasing_by simp_wf; subst v; simp; omega

end LoomE3.Poly12.IntList

namespace LoomE3.Poly12.IntList
open Generated LoomE3.Poly12
set_option maxHeartbeats 4000000
set_option linter.unusedSimpArgs false

theorem monic_valid {v : Value} (h : program.value 15 [v] = some (.nat 1)) :
    program.value 12 [v] = some (.nat 1) := by
  rw [f_monic_value,body_f_monic] at h
  simp only [ev_loc, ev_lit, ev_let, ev_call, ev_tup, ev_cas, ev_prim, ev_len, ev_get,
    ev_onLoc, ev_onCall, ev_cmp, evs, evArms, Option.bind_some, List.getElem?_cons_zero, List.getElem?_cons_succ] at h
  cases hv : program.value 12 [v] with
  | none => simp [hv] at h
  | some x =>
    rw [hv] at h
    cases x <;> simp [cmp,Value.none] at h
    rename_i n
    by_cases he:n=1
    · subst n; rfl
    · simp [he] at h

theorem monicTyped (as : List Int) :
    program.value 15 [pl as] = some (.nat (if 2≤as.length ∧ as.getLastD 0=1 then 1 else 0)) := by
  have ht := validTyped as
  have h1 : Value.case ⟨"zrow",2⟩ 0 (.nat 1) = z 1 := rfl
  rw [f_monic_value,body_f_monic]
  simp only [ev_loc, ev_lit, ev_let, ev_call, ev_tup, ev_cas, ev_prim, ev_len, ev_get,
    ev_onLoc, ev_onCall, ev_cmp, evs, evArms, Option.bind_some, List.getElem?_cons_zero, List.getElem?_cons_succ,ht]
  cases as with
  | nil =>
    simp [pl,vl,Value.empty,lengthEvent,qNatEq_all,cmp_nat,Canon,bridge]
  | cons a as =>
    cases as with
    | nil =>
      simp [pl_cons,pl,vl,Value.empty,lengthEvent,qNE00,qNE20,cmp_nat,getEvent,bridge,Canon]
    | cons b bs =>
      have ht := topVal a (b::bs)
      simp only [pl_cons] at ht
      have hq := zEq cmpLaw ((a::b::bs).getLastD 0) 1
      simp [pl_cons,lengthEvent,qNE20,cmp_nat,getEvent,bridge,ht,h1]
      by_cases hc : Canon (a::b::bs)
      · simp [hc,bridge,cmp_nat]
        simpa [List.getLastD_eq_getLast?,Option.bind_assoc] using hq
      · have hne : (a::b::bs).getLastD 0≠1 := by
          intro hh; exact hc (Or.inr (by omega))
        simp [hc,hne,bridge,cmp_nat,List.getLastD_eq_getLast?] at *
        exact hne

theorem monic_extract {v : Value} (h : program.value 15 [v] = some (.nat 1)) :
    ∃ as : List Int, v=pl as ∧ 2≤as.length ∧ as.getLastD 0=1 := by
  obtain ⟨as,rfl,hc⟩ := valid_extract v (monic_valid h)
  refine ⟨as,rfl,?_⟩
  rw [monicTyped] at h
  split at h
  · assumption
  · cases h

end LoomE3.Poly12.IntList

namespace LoomE3.Poly12.IntList
open Generated LoomE3.Poly12
set_option linter.unusedSimpArgs false

def ans (j : Nat) : Value := .case ⟨"answer",3⟩ j .empty

theorem main_pair {x : Value} {j : Nat}
    (h : program.value 11 [x] = some (ans j)) :
    ∃ f cert, x=.tuple [f,cert] ∧ program.value 15 [f]=some (.nat 1) ∧
      program.value 49 [f,cert]=some (ans j) := by
  rw [main_value,body_main] at h
  simp only [ev_loc, ev_lit, ev_let, ev_call, ev_tup, ev_prim, ev_len, ev_get,ev_cmp,evs,evArms,
    Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ] at h
  cases x with
  | nat n => simp [lengthEvent,qNatEq_all,Value.none,cmp_nat,ans] at h
  | case c k w => simp [lengthEvent,qNatEq_all,Value.none,cmp_nat,ans] at h
  | tuple vs =>
    cases vs with
    | nil => simp [lengthEvent,qNatEq,cmp_nat,ans] at h
    | cons f fs =>
      cases fs with
      | nil => simp [lengthEvent,qNatEq,cmp_nat,ans] at h
      | cons cert rest =>
        cases rest with
        | nil =>
          simp [lengthEvent,qNatEq,cmp_nat,getEvent] at h
          cases hm : program.value 15 [f] with
          | none => simp [hm] at h
          | some w =>
            rw [hm] at h
            cases w <;> simp [cmp,ans,Value.none,option] at h
            rename_i n
            by_cases he : n=1
            · subst n; simp at h
              exact ⟨f,cert,rfl,hm,h⟩
            · simp [he,ans] at h
        | cons a as =>
          have hl : (f::cert::a::as).length ≠ 2 := by simp
          simp [lengthEvent,qNatEq,hl,cmp_nat,ans] at h

theorem main_monic {x : Value} {j : Nat} (h : program.value 11 [x] = some (ans j)) :
    ∃ as : List Int, ∃ cert,
      x=.tuple [pl as,cert] ∧ 2≤as.length ∧ as.getLastD 0=1 ∧
      program.value 49 [pl as,cert]=some (ans j) := by
  obtain ⟨f,cert,rfl,hm,hc⟩ := main_pair h
  obtain ⟨as,rfl,hn,hl⟩ := monic_extract hm
  exact ⟨as,cert,rfl,hn,hl,hc⟩

theorem run_monic {x σ k o j} (h : Runs program σ x k o) (hr : o.result=.returned (ans j)) :
    ∃ as : List Int, ∃ cert, x=.tuple [pl as,cert] ∧ 2≤as.length ∧ as.getLastD 0=1 ∧
      program.value 49 [pl as,cert]=some (ans j) := by
  exact main_monic (value_of_run h hr)

end LoomE3.Poly12.IntList

namespace LoomE3.Poly12.IntList
open Generated LoomE3.Poly12
set_option linter.unusedSimpArgs false

def intRes (a : Int) (p : Nat) : Nat := (a % Int.ofNat p).toNat
variable (hRem : ∀ a : Int, ∀ p : Nat, 0<p →
  program.value 23 [z a,.nat p] = some (.nat (intRes a p)))

include hRem in
theorem resVal (as : List Int) (p : Nat) (hp : 0<p) :
    program.value 26 [pl as,.nat p] = some (nl (as.map fun a=>intRes a p)) := by
  induction as with
  | nil =>
    rw [f_res_value,body_f_res];read
    simp [pl,vl,nl,Value.empty,lengthEvent,qNE00,cmp_nat]
  | cons a as ih =>
    rw [f_res_value,body_f_res];read
    simp only [pl_cons,lengthEvent,List.length_cons,List.length_nil,Nat.reduceAdd,qNE20,Option.bind_some,cmp_nat,getEvent,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.getD_some,hRem a p hp,ih,List.map_cons,nl]
    rfl

end LoomE3.Poly12.IntList

namespace LoomE3.Poly12.IntList
open Generated
theorem remLaw (a : Int) (p : Nat) (hp : 0<p) :
  program.value 23 [z a,.nat p] = some (.nat (intRes a p)) := by
  rw [sameZ]; exact remIntVal a p hp
theorem actualRes (as : List Int) (p : Nat) (hp : 0<p) :
    program.value 26 [pl as,.nat p] = some (LoomE3.Poly12.nl (as.map fun a=>intRes a p)) :=
  resVal remLaw as p hp
end LoomE3.Poly12.IntList

namespace LoomE3.Poly12

theorem sameStep (p t c : Nat) (r d : List Nat) :
    stepN p t c r d = PolyMath.stepN p t c r d := by
  induction d generalizing r c with
  | nil => cases r <;> rfl
  | cons b ds ih => cases r <;> simp [stepN,PolyMath.stepN,ih]

theorem sameRem (p : Nat) (d f : List Nat) :
    remN p d f = PolyMath.remN p d f := by
  induction f with
  | nil => rfl
  | cons c cs ih => simp [remN,PolyMath.remN,ih,sameStep]

end LoomE3.Poly12

namespace LoomE3.Poly12.IntList
open Generated LoomE3.Poly12
set_option linter.unusedSimpArgs false

def factorList (fs : List (List Nat)) : Value := vl (fs.map nl)
def liftN (f : List Nat) : List Int := f.map Int.ofNat
def factorProd : List (List Nat) → List Int
  | [] => [1]
  | f::fs => mulP (liftN f) (factorProd fs)

theorem liftValue (f : List Nat) :
    program.value 29 [nl f] = some (pl (liftN f)) := by
  rw [natpoly]
  congr 1
  simp [pl,liftN,List.map_map]
  rfl

theorem actualFactorProd (fs : List (List Nat)) :
    program.value 42 [factorList fs] = some (pl (factorProd fs)) := by
  induction fs with
  | nil =>
    rw [f_factorprod_value,body_f_factorprod]
    simp only [ev_loc, ev_lit, ev_let, ev_call, ev_tup, ev_cas, ev_prim, ev_len, ev_get,
      ev_onLoc, ev_onCall, ev_cmp, evs, evArms, Option.bind_some, List.getElem?_cons_zero, List.getElem?_cons_succ]
    simp [factorList,vl,Value.empty,lengthEvent,qNE00,cmp_nat,factorProd,pl,z]
  | cons f fs ih =>
    rw [f_factorprod_value,body_f_factorprod]
    simp only [ev_loc, ev_lit, ev_let, ev_call, ev_tup, ev_cas, ev_prim, ev_len, ev_get,
      ev_onLoc, ev_onCall, ev_cmp, evs, evArms, Option.bind_some, List.getElem?_cons_zero, List.getElem?_cons_succ]
    have hi : program.value 42 [vl (fs.map nl)] = some (pl (factorProd fs)) := ih
    simp only [factorList,List.map_cons,vl,lengthEvent,List.length_cons,List.length_nil,Nat.reduceAdd,qNE20,Option.bind_some,cmp_nat,getEvent,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.getD_some,liftValue,hi,actualMul,factorProd]
    rfl
end LoomE3.Poly12.IntList

namespace LoomE3.Poly12
open Generated
set_option linter.unusedSimpArgs false
set_option maxHeartbeats 8000000

def fl (fs : List (List Nat)) : Value := vl (fs.map nl)
def degree (f : List Nat) : Nat := f.length-1

def allowDegree : List (List Nat) → Nat → Bool
  | [],k => k==0
  | f::fs,k => if k=0 then true else allowDegree fs k || (degree f ≤ k && allowDegree fs (k-degree f))

theorem nl_vl (f : List Nat) : nl f=vl (f.map Value.nat) := by
  induction f with
  | nil => rfl
  | cons a as ih => simp [nl,vl,ih]

theorem nl_len (f : List Nat) : program.value 13 [nl f] = some (.nat f.length) := by rw [nl_vl]; simpa using lenVal (f.map Value.nat)

def natBool (b : Bool) : Value := .nat (if b then 1 else 0)

theorem subsetVal (fs : List (List Nat)) (k : Nat) :
    program.value 45 [fl fs,.nat k] = some (natBool (allowDegree fs k)) := by
  induction fs generalizing k with
  | nil =>
    rw [f_subset_value,body_f_subset];read
    simp [fl,vl,Value.empty,lengthEvent,qNE00,cmp_nat,allowDegree,natBool]
    by_cases h:k=0 <;> simp [h]
  | cons f fs ih =>
    rw [f_subset_value,body_f_subset];read
    simp only [fl,List.map_cons,vl,lengthEvent,List.length_cons,List.length_nil,Nat.reduceAdd,qNE20,Option.bind_some,cmp_nat,getEvent,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.getD_some,nl_len,sub_nat]
    have ht (j : Nat) : program.value 45 [vl (List.map nl fs),.nat j] = some (natBool (allowDegree fs j)) := ih j
    simp only [ht,Option.bind_some,natBool,cmp_nat]
    by_cases hk:k=0
    · simp [hk,allowDegree,natBool]
    · have h0 : ¬ k < 0 := by omega
      simp [hk,h0,allowDegree,natBool,degree]
      cases h1 : allowDegree fs k <;> cases h2 : allowDegree fs (k-(f.length-1)) <;>
        by_cases h3 : f.length-1≤k <;> simp_all <;> try omega
      all_goals have hn : ¬ f.length-1 < k := by omega
                have he : f.length-1 ≠ k := by omega
                have hl : ¬ f.length ≤ k+1 := by omega
                simp [hn,he,hl]

/-- A row stores a prime and its list of factors. The degree test ignores the prime value. -/
def rl (rows : List (Nat × List (List Nat))) : Value :=
  vl (rows.map fun r => .tuple [.nat r.1,fl r.2])
def allDegree (rows : List (Nat × List (List Nat))) (k : Nat) : Bool :=
  rows.all fun r=>allowDegree r.2 k

theorem allVal (rows : List (Nat × List (List Nat))) (k : Nat) :
    program.value 46 [rl rows,.nat k] = some (natBool (allDegree rows k)) := by
  induction rows with
  | nil =>
    rw [f_allallow_value,body_f_allallow];read
    simp [rl,vl,Value.empty,lengthEvent,qNE00,cmp_nat,allDegree,natBool]
  | cons r rs ih =>
    obtain ⟨p,fs⟩ := r
    rw [f_allallow_value,body_f_allallow];read
    simp only [rl,List.map_cons,vl,lengthEvent,List.length_cons,List.length_nil,Nat.reduceAdd,qNE20,Option.bind_some,cmp_nat,getEvent,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.getD_some,subsetVal]
    have ht : program.value 46 [vl (List.map (fun r => .tuple [.nat r.1,fl r.2]) rs),.nat k] = some (natBool (allDegree rs k)) := ih
    simp only [ht,natBool,Option.bind_some,cmp_nat]
    cases h : allowDegree fs k
    · have hh : allDegree ((p,fs)::rs) k = false := by simp [allDegree,h]
      rw [hh]; simp [h]
    · have hh : allDegree ((p,fs)::rs) k = allDegree rs k := by simp [allDegree,h]
      rw [hh]; simp [h]

/-- The subset recursion really selects positions, not a set of distinct factor values. -/
inductive Subsum : List (List Nat) → Nat → Prop where
  | nil : Subsum [] 0
  | skip {f fs k} : Subsum fs k → Subsum (f::fs) k
  | take {f fs k} : Subsum fs k → Subsum (f::fs) (degree f+k)

theorem subsum_zero (fs : List (List Nat)) : Subsum fs 0 := by induction fs with | nil=>exact .nil | cons f fs ih=>exact .skip ih

theorem allow_iff (fs : List (List Nat)) (k : Nat) :
    allowDegree fs k=true ↔ Subsum fs k := by
  induction fs generalizing k with
  | nil =>
    simp [allowDegree]; exact ⟨fun h=>h ▸ .nil,fun h=>by cases h;rfl⟩
  | cons f fs ih =>
    by_cases hk:k=0
    · subst k; simp [allowDegree,subsum_zero]
    · simp [allowDegree,hk,ih]
      constructor
      · rintro (h|⟨hle,h⟩)
        · exact .skip h
        · have hv : degree f+(k-degree f)=k := by omega
          exact hv ▸ Subsum.take h
      · intro h
        cases h with
        | skip h => exact .inl h
        | @take _ _ j h => exact .inr ⟨by omega,by simpa using h⟩

end LoomE3.Poly12

namespace LoomE3.Poly12
open Generated
set_option linter.unusedSimpArgs false
set_option maxHeartbeats 4000000

/-- Tests nonzero remainder for each possible monic completion. The low-order prefix
is extended by prepending, exactly as in the program, so no permutation assumption. -/
def enumN (p : Nat) (f : List Nat) : Nat → List Nat → Bool
  | 0,d => !(remN p d f).all (·==0)
  | m+1,d => (List.range p).all fun i=>enumN p f m (i::d)

def digitsN (p : Nat) (f : List Nat) (m : Nat) (d : List Nat) (i : Nat) : Bool :=
  (List.range' i (p-i)).all fun a=>enumN p f m (a::d)

theorem digitsEnd (p : Nat) (f : List Nat) (m : Nat) (d : List Nat) :
    digitsN p f m d p=true := by simp [digitsN]

theorem digitsStep (p : Nat) (f : List Nat) (m : Nat) (d : List Nat) (i : Nat) (hi : i<p) :
    digitsN p f m d i = (enumN p f m (i::d) && digitsN p f m d (i+1)) := by
  unfold digitsN
  have h : p-i = (p-(i+1))+1 := by omega
  rw [h,List.range'_succ]
  rfl

theorem digitsZero (p : Nat) (f : List Nat) (m : Nat) (d : List Nat) :
    digitsN p f m d 0 = enumN p f (m+1) d := by
  simp [digitsN,enumN,List.range_eq_range']

theorem enumVal (p : Nat) (hp : 0<p) (f : List Nat) (hf : PolyMath.Reduced p f)
    (m : Nat) (d : List Nat) (hpos : 0<m+d.length) :
    program.value 37 [nl f,.nat p,.nat (m+d.length),.nat d.length,nl d] =
      some (natBool (enumN p f m d)) := by
  induction m generalizing d with
  | zero =>
    have hd : d≠[] := by intro h; simp [h] at hpos
    rw [f_enum_value,body_f_enum];read
    simp [cmp_nat,remVal p hp d f hd hf,nzNat,enumN,natBool]
    classical
    by_cases h : ∀ x ∈ remN p d f,x=0
    · have hn : ¬ ∃ x, x∈remN p d f ∧ x≠0 := by rintro ⟨x,hx,hne⟩; exact hne (h x hx)
      simp [h,hn]
    · have he : ∃ x, x∈remN p d f ∧ x≠0 := by
        obtain ⟨x,hx⟩ := Classical.not_forall.mp h
        by_cases hm : x∈remN p d f
        · exact ⟨x,hm,fun hz=>hx (fun _=>hz)⟩
        · exact False.elim (hx (fun hmem=>False.elim (hm hmem)))
      simp [h,he]
  | succ m ih =>
    let k := m+1+d.length
    have digits (i : Nat) (hi : i≤p) :
        program.value 38 [nl f,.nat p,.nat k,.nat d.length,nl d,.nat i] =
          some (natBool (digitsN p f m d i)) := by
      induction h : p-i generalizing i with
      | zero =>
        have he : i=p := by omega
        subst i
        rw [f_digits_value,body_f_digits];read
        simp [cmp_nat,digitsEnd,natBool]
      | succ r hr =>
        have hlt : i<p := by omega
        have hs : 0<m+(i::d).length := by simp; omega
        have he := ih (i::d) hs
        have hk : m+(i::d).length=k := by simp [k] <;> omega
        have hn : (i::d).length=d.length+1 := rfl
        rw [hk,hn] at he
        change program.value 37 [nl f,.nat p,.nat k,.nat (d.length+1),.tuple [.nat i,nl d]] = _ at he
        have hstep := hr (i+1) (by omega) (by omega)
        rw [f_digits_value,body_f_digits];read
        simp only [cmp_nat,add_nat,he,Option.bind_some,natBool]
        rw [digitsStep p f m d i hlt]
        simp [hlt,natBool,hstep,cmp_nat]
        cases h' : enumN p f m (i::d) <;> simp [h',natBool,cmp_nat,hstep]
    have hlt : d.length<k := by simp [k] <;> omega
    rw [f_enum_value,body_f_enum];read
    simp [k,cmp_nat,show d.length<m+1+d.length by omega, digits 0 (Nat.zero_le p),digitsZero]

/-- Every admissible residue vector is represented: the relation keeps all completions
by repeatedly prepending a digit. -/
inductive Completion (p : Nat) : Nat → List Nat → List Nat → Prop where
  | base {d} : Completion p 0 d d
  | step {m d e i} : i<p → Completion p m (i::d) e → Completion p (m+1) d e

theorem enum_iff (p : Nat) (f : List Nat) (m : Nat) (d : List Nat) :
    enumN p f m d=true ↔ ∀ e, Completion p m d e → ¬ ∀ x ∈ remN p e f,x=0 := by
  induction m generalizing d with
  | zero =>
    simp [enumN]
    constructor
    · intro h e he; cases he; exact h
    · intro h; exact h d .base
  | succ m ih =>
    simp only [enumN,List.all_eq_true,List.mem_range,ih]
    constructor
    · intro h e he
      cases he with
      | step hlt hc => exact h _ hlt _ hc
    · intro h i hi e hc
      exact h e (.step hi hc)

theorem completion_reverse (p : Nat) (as d : List Nat) (h : PolyMath.Reduced p as) :
    Completion p as.length d (as.reverse++d) := by
  induction as generalizing d with
  | nil => exact .base
  | cons a as ih =>
    have ha := h a (by simp)
    have hs : PolyMath.Reduced p as := fun x hx=>h x (by simp [hx])
    simpa [List.reverse_cons,List.append_assoc] using (Completion.step ha (ih (a::d) hs))

theorem completion_append (p : Nat) (as d : List Nat) (h : PolyMath.Reduced p as) :
    Completion p as.length d (as++d) := by
  have hr : PolyMath.Reduced p as.reverse := fun x hx=>h x (List.mem_reverse.mp hx)
  simpa using completion_reverse p as.reverse d hr

end LoomE3.Poly12

namespace LoomE3.Poly12
open Generated
set_option linter.unusedSimpArgs false
set_option maxHeartbeats 4000000

def degreesN (p : Nat) (f : List Nat) (n k : Nat) : Bool :=
  if 2*k≤n then enumN p f k [] && degreesN p f n (k+1) else true
termination_by n+1-k
decreasing_by omega

theorem degreesVal (p : Nat) (hp : 0<p) (f : List Nat) (hf : PolyMath.Reduced p f)
    (n k : Nat) (hk : 0<k) :
    program.value 39 [nl f,.nat p,.nat n,.nat k] = some (natBool (degreesN p f n k)) := by
  rw [f_irdegrees_value,body_f_irdegrees];read
  simp only [add_nat,cmp_nat]
  rw [degreesN]
  by_cases h:2*k≤n
  · have he := enumVal p hp f hf k [] (by simpa using hk)
    change program.value 37 [nl f,.nat p,.nat k,.nat 0,.tuple []] = _ at he
    have ih := degreesVal p hp f hf n (k+1) (by omega)
    simp only [he,ih,Option.bind_some,natBool,h,ite_true]
    cases h' : enumN p f k [] <;> simp [h',cmp_nat]
    all_goals by_cases hlt:k+k<n <;> by_cases he:k+k=n <;> try omega <;> simp [hlt,he]
  · have hn:¬k+k<n := by omega
    have he:k+k≠n := by omega
    simp [h,hn,he,natBool]
termination_by n+1-k
decreasing_by omega

theorem degrees_iff (p : Nat) (f : List Nat) (n k : Nat) :
    degreesN p f n k=true ↔ ∀ j, k≤j → 2*j≤n → enumN p f j []=true := by
  rw [degreesN]
  by_cases h:2*k≤n
  · simp only [h,ite_true,Bool.and_eq_true,degrees_iff p f n (k+1)]
    constructor
    · rintro ⟨ha,hb⟩ j hj hn
      by_cases he:j=k
      · subst j; exact ha
      · exact hb j (by omega) hn
    · intro h'
      exact ⟨h' k (Nat.le_refl _) h,fun j hj hn=>h' j (by omega) hn⟩
  · simp [h]
    intro j hj hn; omega
termination_by n+1-k
decreasing_by omega

/-- The actual typed degree checker accepting forbids any monic residue divisor in the
enumerated half-degree range. Establishing that all factorization witnesses reduce to
such monic divisors over a field belongs to the mathematical final theorem. -/
theorem noSmallMonicDivisor (p : Nat) (hp : 0<p) (f : List Nat) (hf : PolyMath.Reduced p f)
    (n : Nat) (h : program.value 39 [nl f,.nat p,.nat n,.nat 1] = some (.nat 1)) :
    ∀ d : List Nat, 0<d.length → 2*d.length≤n → PolyMath.Reduced p d →
      ¬ PolyMath.Factor p f (d++[1]) := by
  rw [degreesVal p hp f hf n 1 (by decide)] at h
  have he : degreesN p f n 1 = true := by cases hz:degreesN p f n 1 <;> simp [hz,natBool] at h ⊢
  intro d hd hlen hr hF
  have henum := (degrees_iff p f n 1).1 he d.length (by omega) hlen
  have hc : Completion p d.length [] d := by simpa using completion_append p d [] hr
  have hn := (enum_iff p f d.length []).1 henum d hc
  apply hn
  have hz := PolyMath.horner_factor_converse hp d f (by intro h; simp [h] at hd) hf hF
  rw [sameRem]
  exact hz

end LoomE3.Poly12

namespace LoomE3.Poly12
open Generated
set_option maxHeartbeats 4000000
set_option linter.unusedSimpArgs false

def excludeDegree (rows : List (Nat × List (List Nat))) (n k : Nat) : Bool :=
  if 2*k≤n then
    !allDegree rows k && excludeDegree rows n (k+1)
  else true
termination_by n+1-k
decreasing_by omega

theorem excludeVal (rows : List (Nat × List (List Nat))) (n k : Nat) :
    program.value 47 [rl rows,.nat n,.nat k] = some (natBool (excludeDegree rows n k)) := by
  rw [f_exclude_value,body_f_exclude];read
  simp only [add_nat,cmp_nat,allVal,Option.bind_some,natBool]
  rw [excludeDegree]
  by_cases h:2*k≤n
  · have ih := excludeVal rows n (k+1)
    simp only [ih,natBool,h,ite_true]
    cases h' : allDegree rows k <;> simp [h',cmp_nat]
    all_goals by_cases hlt:k+k<n <;> by_cases he:k+k=n <;> try omega <;> simp [hlt,he]
  · have hn : ¬k+k<n := by omega
    have he : k+k≠n := by omega
    simp [h,hn,he]
termination_by n+1-k
decreasing_by omega

theorem exclude_iff (rows : List (Nat × List (List Nat))) (n k : Nat) :
    excludeDegree rows n k=true ↔ ∀ j, k≤j → 2*j≤n → allDegree rows j=false := by
  rw [excludeDegree]
  by_cases h:2*k≤n
  · simp only [h,ite_true,Bool.and_eq_true,Bool.not_eq_true,exclude_iff rows n (k+1)]
    constructor
    · rintro ⟨ha,hb⟩ j hj hn
      by_cases he:j=k
      · subst j; simpa using ha
      · exact hb j (by omega) hn
    · intro h'
      exact ⟨by simpa using h' k (Nat.le_refl _) h,fun j hj hn=>h' j (by omega) hn⟩
  · simp [h]
    intro j hj hn
    omega
termination_by n+1-k
decreasing_by omega

end LoomE3.Poly12
