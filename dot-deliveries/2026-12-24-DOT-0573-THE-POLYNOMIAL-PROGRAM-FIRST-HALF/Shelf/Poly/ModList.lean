import Shelf.Poly.ModNat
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
