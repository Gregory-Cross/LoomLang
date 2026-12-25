import Init
/-
Polynomials whose coefficients count modulo p, as lists from the constant upwards: division by a polynomial with leading coefficient 1, and why the
degree of a divisor is a sum of degrees of some of the given irreducible factors, if p is prime. No Loom in this file.
-/
set_option linter.unusedSimpArgs false
set_option linter.unusedVariables false
set_option linter.unnecessarySimpa false
set_option linter.deprecated false

namespace LoomE3.Poly12.PolyMath
/-- Low-degree first, coefficients of not-present positions are zero. -/
def coeff : List Nat → Nat → Nat
  | [], _ => 0
  | a :: _, 0 => a
  | _ :: as, n+1 => coeff as n

def add : List Nat → List Nat → List Nat
  | [], ys => ys
  | xs, [] => xs
  | x::xs, y::ys => (x+y)::add xs ys

def scale (a : Nat) : List Nat → List Nat
  | [] => []
  | b::bs => (a*b)::scale a bs

def mul : List Nat → List Nat → List Nat
  | [], _ => []
  | a::as, b => add (scale a b) (0 :: mul as b)

def Congruent (p : Nat) (a b : List Nat) : Prop :=
  ∀ i, coeff a i % p = coeff b i % p

theorem coeff_add (a b : List Nat) (i : Nat) :
    coeff (add a b) i = coeff a i + coeff b i := by
  induction a generalizing b i with
  | nil => simp [add, coeff]
  | cons a as ih =>
    cases b with
    | nil => simp [add, coeff]
    | cons b bs =>
      cases i <;> simp [add, coeff, ih]

theorem coeff_scale (a : Nat) (b : List Nat) (i : Nat) :
    coeff (scale a b) i = a * coeff b i := by
  induction b generalizing i with
  | nil => simp [scale, coeff]
  | cons b bs ih => cases i <;> simp [scale, coeff, ih]

theorem coeff_ge_length {a : List Nat} {i : Nat} (h : a.length ≤ i) :
    coeff a i = 0 := by
  induction a generalizing i with
  | nil => rfl
  | cons x xs ih =>
    cases i with
    | zero => simp at h
    | succ i =>
      simp only [List.length_cons, Nat.succ_le_succ_iff] at h
      simp [coeff, ih h]

theorem congruent_refl (p : Nat) (a : List Nat) : Congruent p a a := fun _ => rfl

theorem congruent_trans {p : Nat} {a b c : List Nat}
    (h : Congruent p a b) (k : Congruent p b c) : Congruent p a c :=
  fun i => (h i).trans (k i)

theorem congruent_symm {p : Nat} {a b : List Nat}
    (h : Congruent p a b) : Congruent p b a := fun i => (h i).symm

theorem congruent_add {p : Nat} {a b c d : List Nat}
    (h : Congruent p a b) (k : Congruent p c d) :
    Congruent p (add a c) (add b d) := by
  intro i
  simp only [coeff_add]
  rw [Nat.add_mod (coeff a i) (coeff c i), Nat.add_mod (coeff b i) (coeff d i), h i, k i]

theorem congruent_cons {p a b : Nat} {as bs : List Nat}
    (h : a % p = b % p) (k : Congruent p as bs) :
    Congruent p (a::as) (b::bs) := by
  intro i
  cases i with
  | zero => exact h
  | succ i => exact k i

def stepN (p t c : Nat) (r d : List Nat) : List Nat :=
  match r,d with
  | a::as,b::bs => ((c+p-(t*b)%p)%p)::stepN p t a as bs
  | _,_=>[]

/-- d stores the k low coefficients of the monic divisor; its high 1 is implicit. -/
def remN (p : Nat) (d : List Nat) : List Nat → List Nat
  | [] => List.replicate d.length 0
  | c::f =>
    let r := remN p d f
    stepN p (r.getLastD 0) c r d

def Reduced (p : Nat) (a : List Nat) : Prop := ∀ x ∈ a, x < p

theorem step_length (p t c : Nat) (r d : List Nat) (h : r.length = d.length) :
    (stepN p t c r d).length = d.length := by
  induction d generalizing r c with
  | nil => cases r <;> simp_all [stepN]
  | cons b bs ih =>
    cases r with
    | nil => simp at h
    | cons a as =>
      simp only [List.length_cons, Nat.succ.injEq] at h
      simp [stepN, ih a as h]

theorem step_reduced {p : Nat} (hp : 0 < p) (t c : Nat) (r d : List Nat) :
    Reduced p (stepN p t c r d) := by
  induction d generalizing r c with
  | nil => cases r <;> simp [stepN, Reduced]
  | cons b bs ih =>
    cases r with
    | nil => simp [stepN, Reduced]
    | cons a as =>
      intro x hx
      simp only [stepN, List.mem_cons] at hx
      rcases hx with rfl | hx
      · exact Nat.mod_lt _ hp
      · exact ih a as _ hx

theorem rem_length (p : Nat) (d f : List Nat) : (remN p d f).length = d.length := by
  induction f with
  | nil => simp [remN]
  | cons c f ih => simp only [remN]; exact step_length _ _ _ _ _ ih

theorem rem_reduced {p : Nat} (hp : 0 < p) (d f : List Nat) : Reduced p (remN p d f) := by
  cases f with
  | nil => intro x hx; simp [remN, List.mem_replicate] at hx; omega
  | cons c f => exact step_reduced hp _ _ _ _

theorem submod_add_back {p c t b : Nat} (hp : 0 < p) (hc : c < p) :
    (((c+p-(t*b)%p)%p) + t*b) % p = c := by
  have hm : (t*b)%p < p := Nat.mod_lt _ hp
  have hle : (t*b)%p ≤ c+p := by omega
  calc
    _ = (((c+p-(t*b)%p)%p)%p + (t*b)%p)%p := by rw [Nat.add_mod ((c+p-(t*b)%p)%p) (t*b)]
    _ = ((c+p-(t*b)%p)+(t*b)%p)%p := by
          rw [Nat.mod_mod]
          exact (by simpa only [Nat.mod_mod] using (Nat.add_mod (c+p-(t*b)%p) ((t*b)%p) p).symm)
    _ = (c+p)%p := by rw [Nat.sub_add_cancel hle]
    _ = c := by simp [Nat.add_mod, Nat.mod_eq_of_lt hc]

theorem step_relation {p : Nat} (hp : 0 < p) (t c : Nat) (r d : List Nat)
    (h : r.length = d.length) (hr : Reduced p r) (hc : c < p)
    (ht : t = r.getLastD c) :
    Congruent p (add (stepN p t c r d) (scale t (d ++ [1]))) (c::r) := by
  induction d generalizing r c with
  | nil =>
      cases r with
      | nil =>
        simp [List.getLastD] at ht
        subst t
        intro i
        cases i <;> simp [stepN, add, scale, coeff]
      | cons a as => simp at h
  | cons b bs ih =>
    cases r with
    | nil => simp at h
    | cons a as =>
      simp only [List.length_cons, Nat.succ.injEq] at h
      have ha : a < p := hr a (by simp)
      have hr' : Reduced p as := fun x hx => hr x (by simp [hx])
      have ht' : t = as.getLastD a := by
        cases as <;> simpa [List.getLastD] using ht
      intro i
      cases i with
      | zero =>
          simp only [stepN, List.cons_append, scale, add, coeff]
          rw [submod_add_back hp hc]
          exact (Nat.mod_eq_of_lt hc).symm
      | succ i =>
          exact ih a as h hr' ha ht' i

def Factor (p : Nat) (f d : List Nat) : Prop := ∃ q, Congruent p f (mul q d)

theorem coeff_zero_replicate (n i : Nat) : coeff (List.replicate n 0) i = 0 := by
  induction n generalizing i with
  | zero => simp [coeff]
  | succ n ih => cases i <;> simp [List.replicate_succ, coeff, ih]

theorem coeff_all_zero {a : List Nat} (h : ∀ x ∈ a, x=0) (i : Nat) :
    coeff a i = 0 := by
  induction a generalizing i with
  | nil => rfl
  | cons a as ih =>
    have ha : a=0 := h a (by simp)
    have htail : ∀ x ∈ as, x=0 := fun x hx => h x (by simp [hx])
    cases i <;> simp [coeff,ha,ih htail]

theorem coeff_mul_cons (t : Nat) (q d : List Nat) (i : Nat) :
    coeff (mul (t::q) d) i = t * coeff d i + coeff (0 :: mul q d) i := by
  simp [mul, coeff_add, coeff_scale]

theorem mod_add_congr {a b c d p : Nat} (h : a%p=b%p) (k : c%p=d%p) :
    (a+c)%p=(b+d)%p := by
  rw [Nat.add_mod a c, Nat.add_mod b d, h,k]

theorem last_default_nonempty (a : List Nat) (h : a ≠ []) (c : Nat) :
    a.getLastD 0 = a.getLastD c := by
  cases a with
  | nil => contradiction
  | cons x xs => simp [List.getLastD]

/-- Monic Horner division: an explicit quotient exists with coefficientwise equality
    modulo p, no inference from finite-field point evaluations. -/
theorem horner_decomp {p : Nat} (hp : 0 < p) (d f : List Nat) (hd : d ≠ [])
    (hf : Reduced p f) :
    ∃ q, Congruent p f (add (mul q (d++[1])) (remN p d f)) := by
  induction f with
  | nil =>
      refine ⟨[],?_⟩
      intro i
      simp [remN,mul,add,coeff,coeff_zero_replicate]
  | cons c f ih =>
      have hc : c < p := hf c (by simp)
      have hf' : Reduced p f := fun x hx => hf x (by simp [hx])
      rcases ih hf' with ⟨q,hq⟩
      let r := remN p d f
      let t := r.getLastD 0
      have hlen : r.length=d.length := rem_length p d f
      have hr : Reduced p r := rem_reduced hp d f
      have hne : r ≠ [] := by intro h; rw [h] at hlen; cases d <;> simp_all
      have ht : t=r.getLastD c := last_default_nonempty r hne c
      have hs := step_relation hp t c r d hlen hr hc ht
      refine ⟨t::q,?_⟩
      intro i
      change coeff (c::f) i % p = coeff (add (mul (t::q) (d++[1])) (stepN p t c r d)) i % p
      simp only [coeff_add, coeff_mul_cons]
      have hs' : (coeff (stepN p t c r d) i + t*coeff (d++[1]) i)%p =
        coeff (c::r) i % p := by
          simpa only [coeff_add,coeff_scale] using hs i
      have eq1 : (t*coeff (d++[1]) i + coeff (0::mul q (d++[1])) i + coeff (stepN p t c r d) i)%p =
        (coeff (0::mul q (d++[1])) i + coeff (c::r) i)%p := by
        rw [show t*coeff (d++[1]) i + coeff (0::mul q (d++[1])) i + coeff (stepN p t c r d) i =
          coeff (0::mul q (d++[1])) i + (coeff (stepN p t c r d) i + t*coeff (d++[1]) i) by omega]
        exact mod_add_congr rfl hs'
      rw [eq1]
      cases i with
      | zero => simp [coeff]
      | succ i => simpa only [coeff,coeff_add] using hq i

theorem horner_factor {p : Nat} (hp : 0 < p) (d f : List Nat) (hd : d ≠ [])
    (hf : Reduced p f) (hz : ∀ x ∈ remN p d f, x=0) :
    Factor p f (d++[1]) := by
  rcases horner_decomp hp d f hd hf with ⟨q,hq⟩
  refine ⟨q,?_⟩
  intro i
  simpa [coeff_add,coeff_all_zero hz i] using hq i

def Degree (p : Nat) (f : List Nat) (n : Nat) : Prop :=
  coeff f n % p ≠ 0 ∧ ∀ i, n < i → coeff f i % p = 0

theorem coeff_append_one (d : List Nat) : coeff (d++[1]) d.length = 1 := by
  induction d with
  | nil => rfl
  | cons a as ih => simpa [coeff] using ih

theorem degree_monic {p : Nat} (hp : 1 < p) (d : List Nat) :
    Degree p (d++[1]) d.length := by
  constructor
  · rw [coeff_append_one, Nat.mod_eq_of_lt hp]; decide
  · intro i hi
    have h : (d++[1]).length ≤ i := by simp; omega
    rw [coeff_ge_length h]; simp

end LoomE3.Poly12.PolyMath

namespace LoomE3.Poly12.PolyMath
theorem congruent_mul {p : Nat} {a b : List Nat} (h : Congruent p a b) (d : List Nat) :
    Congruent p (mul a d) (mul b d) := by
  induction a generalizing b with
  | nil =>
    induction b with
    | nil => exact congruent_refl _ _
    | cons b bs ih =>
      have hb : b%p=0 := (h 0).symm
      have ht : Congruent p [] bs := fun i => h (i+1)
      intro i
      rw [coeff_mul_cons,Nat.add_mod,Nat.mul_mod b (coeff d i),hb]
      have hz : coeff (0::mul bs d) i % p = 0 := by
        cases i with
        | zero => rfl
        | succ i => exact (ih ht i).symm
      simp [hz,coeff,mul]
  | cons a as ih =>
    cases b with
    | nil =>
      have ha : a%p=0 := h 0
      have ht : Congruent p as [] := fun i => h (i+1)
      intro i
      rw [coeff_mul_cons,Nat.add_mod,Nat.mul_mod a (coeff d i),ha]
      have hz : coeff (0::mul as d) i % p = 0 := by
        cases i with
        | zero => rfl
        | succ i => exact ih ht i
      simp [hz,coeff,mul]
    | cons b bs =>
      have hh : a%p=b%p := h 0
      have ht : Congruent p as bs := fun i => h (i+1)
      intro i
      rw [coeff_mul_cons,coeff_mul_cons]
      apply mod_add_congr
      · rw [Nat.mul_mod a (coeff d i),Nat.mul_mod b (coeff d i),hh]
      · cases i with
        | zero => rfl
        | succ i => exact ih ht i
end LoomE3.Poly12.PolyMath
namespace LoomE3.Poly12.PolyMath
theorem mod_cancel_left {p a b c : Nat} (hp : 0<p)
    (h : (c+a)%p=(c+b)%p) : a%p=b%p := by
  let t := p-c%p
  have ht : (c+t)%p=0 := by
    rw [Nat.add_mod c t]
    have hle : c%p ≤ p := Nat.le_of_lt (Nat.mod_lt _ hp)
    have hsum : c%p + t = p := Nat.add_sub_of_le hle
    have hm := (Nat.add_mod (c%p) t p).symm
    simp only [Nat.mod_mod] at hm
    rw [hm]
    rw [hsum]
    simp
  have h' := mod_add_congr h (show t%p=t%p from rfl)
  rw [show c+a+t=c+t+a by omega, show c+b+t=c+t+b by omega] at h'
  rw [Nat.add_mod (c+t) a,Nat.add_mod (c+t) b,ht] at h'
  simpa using h'

theorem high_zero {p : Nat} (d a : List Nat)
    (h : ∀ i, d.length ≤ i → coeff (mul a (d++[1])) i % p = 0) :
    Congruent p a [] := by
  induction a with
  | nil => exact congruent_refl _ _
  | cons a as ih =>
    have htail : ∀ i, d.length ≤ i → coeff (mul as (d++[1])) i % p=0 := by
      intro i hi
      have hh := h (i+1) (by omega)
      rw [coeff_mul_cons,coeff_ge_length (show (d++[1]).length ≤ i+1 by simp;omega)] at hh
      simpa [coeff] using hh
    have ht := ih htail
    have hh := h d.length (by omega)
    rw [coeff_mul_cons,coeff_append_one,Nat.mul_one] at hh
    have hz : coeff (0::mul as (d++[1])) d.length % p=0 := by
      cases hd : d.length with
      | zero => rfl
      | succ k => simpa [coeff,hd,mul] using congruent_mul ht (d++[1]) k
    have ha : a%p=0 := by
      rw [Nat.add_mod a _,hz,Nat.add_zero,Nat.mod_mod] at hh
      exact hh
    intro i
    cases i with
    | zero => exact ha
    | succ i => exact ht i

theorem high_injective {p : Nat} (hp : 0<p) (d a b : List Nat)
    (h : ∀ i, d.length ≤ i → coeff (mul a (d++[1])) i % p = coeff (mul b (d++[1])) i % p) :
    Congruent p a b := by
  induction a generalizing b with
  | nil => exact congruent_symm (high_zero d b (fun i hi => (h i hi).symm))
  | cons a as ih =>
    cases b with
    | nil => exact high_zero d (a::as) h
    | cons b bs =>
      have htail : ∀ i, d.length ≤ i → coeff (mul as (d++[1])) i % p= coeff (mul bs (d++[1])) i%p := by
        intro i hi
        have hh := h (i+1) (by omega)
        rw [coeff_mul_cons,coeff_mul_cons,coeff_ge_length (show (d++[1]).length ≤ i+1 by simp;omega)] at hh
        simpa [coeff] using hh
      have ht := ih bs htail
      have hh := h d.length (by omega)
      rw [coeff_mul_cons,coeff_mul_cons,coeff_append_one,Nat.mul_one,Nat.mul_one] at hh
      have hz : coeff (0::mul as (d++[1])) d.length % p=coeff (0::mul bs (d++[1])) d.length % p := by
        cases hd : d.length with
        | zero => rfl
        | succ k => exact congruent_mul ht (d++[1]) k
      have heq := mod_add_congr (show b%p=b%p from rfl) hz
      have ha : a%p=b%p := mod_cancel_left hp (c:=coeff (0::mul as (d++[1])) d.length)
        (by rw [Nat.add_comm _ a,Nat.add_comm _ b]; exact hh.trans heq.symm)
      exact congruent_cons ha ht

theorem coeff_mem {a : List Nat} {x : Nat} (h : x ∈ a) : ∃ i, coeff a i=x := by
  induction a with
  | nil => simp at h
  | cons a as ih =>
      rcases List.mem_cons.mp h with h | h
      · exact ⟨0,h.symm⟩
      · rcases ih h with ⟨i,hi⟩
        exact ⟨i+1,hi⟩

theorem horner_factor_converse {p : Nat} (hp : 0<p) (d f : List Nat) (hd : d ≠ []) (hf : Reduced p f)
    (hF : Factor p f (d++[1])) : ∀ x ∈ remN p d f, x=0 := by
  rcases hF with ⟨q,hq⟩
  rcases horner_decomp hp d f hd hf with ⟨s,hs⟩
  have hhi : ∀ i, d.length ≤ i → coeff (mul s (d++[1])) i%p=coeff (mul q (d++[1])) i%p := by
    intro i hi
    have hh := (hs i).symm.trans (hq i)
    rw [coeff_add,coeff_ge_length (a:=remN p d f) (by rw [rem_length]; exact hi),Nat.add_zero] at hh
    exact hh
  have hsq := congruent_mul (high_injective hp d s q hhi) (d++[1])
  intro x hx
  rcases coeff_mem hx with ⟨i,hi⟩
  have hh := (hs i).symm.trans (hq i)
  simp only [coeff_add,hi] at hh
  have hbase := mod_add_congr (hsq i).symm (show 0%p=0%p from rfl)
  have hx0 : (coeff (mul s (d++[1])) i + x)%p = (coeff (mul s (d++[1])) i + 0)%p := by
    simpa using hh.trans (hsq i).symm
  have hhx : x%p=0 := by simpa using mod_cancel_left hp hx0
  simpa [Nat.mod_eq_of_lt (rem_reduced hp d f x hx)] using hhx
end LoomE3.Poly12.PolyMath

namespace LoomE3.Poly12.PrimeInverse
def Prime (p : Nat) : Prop := 1<p ∧ ∀ d:Nat, d∣p → d=1 ∨ d=p

/-- Integer Bezout by the natural Euclidean recursion. -/
theorem bezout (a b : Nat) : ∃ u v : Int, (a.gcd b : Int) = u*(a:Int)+v*(b:Int) := by
  by_cases h:a=0
  · subst a; exact ⟨0,1,by simp⟩
  · rcases bezout (b%a) a with ⟨u,v,hb⟩
    refine ⟨v-u*(b/a:Nat), u, ?_⟩
    rw [Nat.gcd_rec]
    have he : (b:Int)=((b%a:Nat):Int)+(a:Int)*((b/a:Nat):Int) := by
      exact_mod_cast (Nat.mod_add_div b a).symm
    rw [hb]
    rw [he]
    simp only [Int.sub_mul,Int.mul_add]
    rw [show u * ((b/a:Nat):Int) * (a:Int) = u * ((a:Int) * ((b/a:Nat):Int)) by ac_rfl]
    omega
termination_by a
decreasing_by exact Nat.mod_lt _ (by omega)

/-- Prime premise used only to force the gcd of a nonzero residue and p to 1. -/
theorem gcd_one {p a : Nat} (hp:Prime p) (ha:0<a) (hb:a<p) : a.gcd p=1 := by
  rcases hp.2 _ (Nat.gcd_dvd_right a p) with h|h
  · exact h
  · have h' : p∣a := h ▸ Nat.gcd_dvd_left a p
    have hl := Nat.le_of_dvd ha h'
    omega

theorem inverse {p a : Nat} (hp:Prime p) (ha:0<a) (hb:a<p) :
    ∃ b:Nat, b<p ∧ (a*b)%p=1 := by
  rcases bezout a p with ⟨u,v,h⟩
  rw [gcd_one hp ha hb] at h
  have hp0 : (p:Int) ≠ 0 := by
    have := hp.1; omega
  let b := (u%(p:Int)).toNat
  have hbcast : (b:Int)=u%(p:Int) := Int.toNat_of_nonneg (Int.emod_nonneg _ hp0)
  refine ⟨b, ?_, ?_⟩
  · have hlt := Int.emod_lt_of_pos u (show 0<(p:Int) by have := hp.1; omega)
    omega
  · have hm := congrArg (fun x:Int=>x%(p:Int)) h
    change (1:Int)%(p:Int) = (u*(a:Int)+v*(p:Int))%(p:Int) at hm
    rw [Int.emod_eq_of_lt (by decide : (0:Int)≤1) (by have := hp.1; omega : (1:Int)<(p:Int))] at hm
    rw [Int.add_emod,Int.mul_emod v (p:Int) (p:Int),Int.emod_self,Int.mul_zero,Int.zero_emod,Int.add_zero,Int.emod_emod] at hm
    rw [Int.mul_emod u (a:Int) (p:Int),← hbcast,Int.emod_eq_of_lt (by omega : (0:Int) ≤ (a:Int)) (by omega : (a:Int)<(p:Int))] at hm
    rw [Int.mul_comm,← Int.natCast_mul,← Int.natCast_emod] at hm
    omega

/-- Nonzero product of two nonzero residues: derived from inverse, no field axiom. -/
theorem no_zero_divisors {p a b:Nat} (hp:Prime p) (ha:0<a) (hA:a<p) (hb:0<b) (hB:b<p) :
    (a*b)%p ≠ 0 := by
  intro hz
  rcases inverse hp ha hA with ⟨u,hu,hinv⟩
  have h1 : (a*u*b)%p = b := by
    rw [Nat.mul_mod (a*u) b p,hinv,Nat.one_mul,Nat.mod_mod,Nat.mod_eq_of_lt hB]
  have h2 : (a*u*b)%p = 0 := by
    rw [show a*u*b=a*b*u by ac_rfl,Nat.mul_mod (a*b) u p,hz,Nat.zero_mul,Nat.zero_mod]
  omega
end LoomE3.Poly12.PrimeInverse

namespace LoomE3.Poly12.PolyMath

/-- Formal exact coefficient equality, allowing trailing zero storage. -/
def EqP (a b : List Nat) : Prop := ∀ i, coeff a i=coeff b i

theorem EqP.mod {a b : List Nat} (h : EqP a b) (p : Nat) : Congruent p a b := fun i=>congrArg (fun x=>x%p) (h i)

def convolution : List Nat → List Nat → Nat → Nat
  | [],_,_=>0
  | x::_,b,0=>x*coeff b 0
  | x::xs,b,i+1=>x*coeff b (i+1)+convolution xs b i

theorem coeff_mul (a b : List Nat) (i : Nat) : coeff (mul a b) i=convolution a b i := by
  induction a generalizing i with
  | nil=>rfl
  | cons x xs ih=>rw [coeff_mul_cons]; cases i <;> simp [convolution,coeff,ih]

theorem conv_nil_right (a : List Nat) (i : Nat) : convolution a [] i=0 := by
  induction a generalizing i with
  | nil=>rfl
  | cons x xs ih=>cases i <;> simp [convolution,coeff,ih]

theorem conv_cons_right (a : List Nat) (x : Nat) (xs : List Nat) (i : Nat) :
    convolution a (x::xs) (i+1)=x*coeff a (i+1)+convolution a xs i := by
  induction a generalizing i with
  | nil=>simp [convolution,coeff]
  | cons a as ih=>
    cases i with
    | zero =>
      simp [convolution,coeff,Nat.mul_comm,Nat.add_comm]
      cases as <;> simp [convolution,coeff,Nat.mul_comm]
    | succ i=>simp [convolution,coeff,ih]; ac_rfl

theorem conv_comm (a b : List Nat) (i : Nat) : convolution a b i=convolution b a i := by
  induction a generalizing i with
  | nil=>simp [convolution,conv_nil_right]
  | cons x xs ih=>
    cases i with
    | zero=>cases b <;> simp [convolution,coeff,Nat.mul_comm]
    | succ i=>rw [convolution,conv_cons_right,ih]

theorem mul_comm_exact (a b : List Nat) : EqP (mul a b) (mul b a) := by
  intro i; simp [coeff_mul,conv_comm]

theorem mul_comm (p : Nat) (a b : List Nat) : Congruent p (mul a b) (mul b a) :=
  (mul_comm_exact a b).mod p

theorem conv_add_right (a b c : List Nat) (i : Nat) :
    convolution a (add b c) i=convolution a b i+convolution a c i := by
  induction a generalizing i with
  | nil=>simp [convolution]
  | cons x xs ih=>
    cases i with
    | zero=>simp [convolution,coeff_add,Nat.mul_add]
    | succ i=>simp [convolution,coeff_add,Nat.mul_add,ih]; ac_rfl

theorem conv_add_left (a b c : List Nat) (i : Nat) :
    convolution (add a b) c i=convolution a c i+convolution b c i := by
  rw [conv_comm (add a b),conv_add_right,conv_comm c a,conv_comm c b]

theorem mul_add_right_exact (a b c : List Nat) : EqP (mul a (add b c)) (add (mul a b) (mul a c)) := by
  intro i; simp [coeff_mul,coeff_add,conv_add_right]

theorem conv_scale_right (x : Nat) (a b : List Nat) (i : Nat) :
    convolution a (scale x b) i=x*convolution a b i := by
  induction a generalizing i with
  | nil=>simp [convolution]
  | cons y ys ih=>cases i <;> simp [convolution,coeff_scale,ih,Nat.mul_add,Nat.mul_left_comm]

theorem conv_scale_left (x : Nat) (a b : List Nat) (i : Nat) :
    convolution (scale x a) b i=x*convolution a b i := by
  rw [conv_comm (scale x a),conv_scale_right,conv_comm b a]

theorem mul_scale_left_exact (x : Nat) (a b : List Nat) : EqP (mul (scale x a) b) (scale x (mul a b)) := by
  intro i; simp [coeff_mul,coeff_scale,conv_scale_left]

theorem mul_scale_right_exact (x : Nat) (a b : List Nat) : EqP (mul a (scale x b)) (scale x (mul a b)) := by
  intro i; simp [coeff_mul,coeff_scale,conv_scale_right]

theorem mul_assoc_exact (a b c : List Nat) : EqP (mul (mul a b) c) (mul a (mul b c)) := by
  induction a with
  | nil=>intro i; rfl
  | cons x xs ih=>
    intro i
    rw [coeff_mul,coeff_mul,mul,conv_add_left,conv_scale_left]
    cases i with
    | zero=>simp [convolution,coeff_mul]
    | succ i=>
      simp only [convolution,Nat.zero_mul,Nat.zero_add,coeff_mul]
      have hh:=ih i
      simp only [coeff_mul] at hh
      rw [hh]

theorem mul_assoc (p : Nat) (a b c : List Nat) : Congruent p (mul (mul a b) c) (mul a (mul b c)) :=
  (mul_assoc_exact a b c).mod p

theorem congruent_mul_right {p : Nat} (a : List Nat) {b c : List Nat} (h : Congruent p b c) :
    Congruent p (mul a b) (mul a c) :=
  congruent_trans (mul_comm p a b) (congruent_trans (congruent_mul h a) (mul_comm p c a))

theorem congruent_mul_both {p : Nat} {a b c d : List Nat}
    (h : Congruent p a b) (k : Congruent p c d) : Congruent p (mul a c) (mul b d) :=
  congruent_trans (congruent_mul h c) (congruent_mul_right b k)

theorem congruent_scale {p x : Nat} {a b : List Nat} (h : Congruent p a b) :
    Congruent p (scale x a) (scale x b) := by
  intro i; simp only [coeff_scale]
  rw [Nat.mul_mod x (coeff a i),Nat.mul_mod x (coeff b i),h i]

theorem mul_one_exact (a : List Nat) : EqP (mul a [1]) a := by
  intro i
  rw [mul_comm_exact a [1] i,coeff_mul]
  cases i <;> simp [convolution,conv_nil_right]

theorem mul_one (p : Nat) (a : List Nat) : Congruent p (mul a [1]) a :=
  (mul_one_exact a).mod p

theorem mul_zero (p : Nat) (a : List Nat) : Congruent p (mul a []) [] := by
  intro i; simp [coeff_mul,conv_nil_right,coeff]

theorem monic_cancel {p : Nat} (hp : 0<p) (d : List Nat) {a b : List Nat}
    (h : Congruent p (mul a (d++[1])) (mul b (d++[1]))) :
    Congruent p a b := high_injective hp d a b (fun i _=>h i)

theorem monic_cancel_left {p : Nat} (hp : 0<p) (d : List Nat) {a b : List Nat}
    (h : Congruent p (mul (d++[1]) a) (mul (d++[1]) b)) :
    Congruent p a b :=
  monic_cancel hp d (congruent_trans (mul_comm p a (d++[1])) (congruent_trans h (mul_comm p (d++[1]) b)))

theorem degree_congr {p : Nat} {a b : List Nat} {n : Nat}
    (h : Congruent p a b) (d : Degree p a n) : Degree p b n :=
  ⟨fun hz=>d.1 ((h n).trans hz),fun i hi=>(h i).symm.trans (d.2 i hi)⟩

theorem degree_unique {p : Nat} {a : List Nat} {m n : Nat} (hm : Degree p a m) (hn : Degree p a n) : m=n := by
  apply Classical.byContradiction; intro h
  by_cases hlt:m<n
  · exact hn.1 (hm.2 n hlt)
  · exact hm.1 (hn.2 m (by omega))

theorem degree_exists {p : Nat} (a : List Nat) (h : ¬Congruent p a []) :
    ∃ n, Degree p a n := by
  induction a with
  | nil=>exact False.elim (h (congruent_refl p []))
  | cons x xs ih=>
    classical
    by_cases ht : Congruent p xs []
    · refine ⟨0,?_ ,?_⟩
      · intro hx
        apply h
        intro i
        cases i with
        | zero=>exact hx
        | succ i=>exact ht i
      · intro i hi; cases i with
        | zero=>omega
        | succ i=>exact ht i
    · obtain ⟨n,hn⟩:=ih ht
      exact ⟨n+1,hn.1,fun i hi=>by cases i with | zero=>omega | succ i=>exact hn.2 i (by omega)⟩

/-- Above m+n the convolution is zero modulo p, and at m+n the leading coefficients
multiply. Neither fact needs primality. Degree additivity uses no-zero-divisors separately. -/
theorem leading_product {p : Nat} (a b : List Nat) (m n : Nat)
    (ha : Degree p a m) (hb : Degree p b n) :
    (∀ i,m+n<i→coeff (mul a b) i%p=0) ∧
      coeff (mul a b) (m+n)%p=(coeff a m*coeff b n)%p := by
  induction a generalizing m with
  | nil=>exact False.elim (ha.1 (by simp [coeff]))
  | cons x xs ih=>
    cases m with
    | zero=>
      have hz : Congruent p xs [] := fun i=>ha.2 (i+1) (by omega)
      have hzprod := congruent_mul hz b
      refine ⟨?_,?_⟩
      · intro i hi
        cases i with
        | zero=>omega
        | succ i=>
          rw [coeff_mul_cons,coeff,Nat.add_mod,Nat.mul_mod x _ p,hb.2 (i+1) (by omega)]
          have h0 : coeff (mul xs b) i%p=0 := hzprod i
          simp [h0]
      · cases n with
        | zero=>simp [coeff_mul_cons,coeff]
        | succ n=>
          rw [Nat.zero_add,coeff_mul_cons,coeff,Nat.add_mod]
          have h0 : coeff (mul xs b) n%p=0 := hzprod n
          simp only [coeff,h0,Nat.add_zero,Nat.mod_mod]
    | succ m=>
      have ht:Degree p xs m:=⟨ha.1,fun i hi=>ha.2 (i+1) (by omega)⟩
      obtain ⟨hhigh,hlead⟩:=ih m ht
      refine ⟨?_,?_⟩
      · intro i hi
        cases i with
        | zero=>omega
        | succ i=>
          rw [coeff_mul_cons,coeff,Nat.add_mod,Nat.mul_mod x _ p,hb.2 (i+1) (by omega),hhigh i (by omega)]
          simp
      · rw [show m+1+n=m+n+1 by omega,coeff_mul_cons,coeff,Nat.add_mod,Nat.mul_mod x _ p,hb.2 _ (by omega),hlead]
        simp [coeff]

theorem degree_mul {p : Nat} (hp : PrimeInverse.Prime p) {a b : List Nat} {m n : Nat}
    (ha : Degree p a m) (hb : Degree p b n) : Degree p (mul a b) (m+n) := by
  obtain ⟨hh,hl⟩:=leading_product a b m n ha hb
  refine ⟨?_,hh⟩
  rw [hl,Nat.mul_mod (coeff a m) (coeff b n)]
  have hz:=PrimeInverse.no_zero_divisors hp (a:=coeff a m%p) (b:=coeff b n%p)
    (by have :=ha.1; omega) (Nat.mod_lt _ (by have :=hp.1; omega))
    (by have :=hb.1; omega) (Nat.mod_lt _ (by have :=hp.1; omega))
  exact hz

/-- The first n coefficients, reduced modulo p, regardless of stored padding. -/
def lowCoeffs (p : Nat) (a : List Nat) (n : Nat) : List Nat :=
  match n with
  | 0 => []
  | n+1 => (coeff a 0 % p)::lowCoeffs p a.tail n

theorem coeff_tail (a : List Nat) (i : Nat) : coeff a.tail i=coeff a (i+1) := by cases a <;> rfl

theorem low_length (p : Nat) (a : List Nat) (n : Nat) : (lowCoeffs p a n).length=n := by
  induction n generalizing a with
  | zero=>rfl
  | succ n ih=>simp [lowCoeffs,ih]

theorem low_reduced {p : Nat} (hp : 0<p) (a : List Nat) (n : Nat) : Reduced p (lowCoeffs p a n) := by
  induction n generalizing a with
  | zero=>simp [lowCoeffs,Reduced]
  | succ n ih=>
    intro x hx
    rw [lowCoeffs] at hx
    rcases List.mem_cons.mp hx with hx|hx
    · rw [hx]; exact Nat.mod_lt _ hp
    · exact ih _ x hx

theorem low_spec (p : Nat) (a : List Nat) (n i : Nat) :
    coeff (lowCoeffs p a n++[1]) i =
      if i<n then coeff a i%p else if i=n then 1 else 0 := by
  induction n generalizing a i with
  | zero => cases i <;> simp [lowCoeffs,coeff]
  | succ n ih =>
    cases i with
    | zero=>simp [lowCoeffs,coeff]
    | succ i=>
      simp only [lowCoeffs,List.cons_append,coeff,ih,coeff_tail,Nat.succ_lt_succ_iff,Nat.succ.injEq]

def Monic (p : Nat) (a : List Nat) : Prop :=
  ∃ n, Degree p a n ∧ coeff a n%p=1

theorem monic_literal {p : Nat} (hp : 1<p) (d : List Nat) : Monic p (d++[1]) :=
  ⟨d.length,degree_monic hp d,by rw [coeff_append_one,Nat.mod_eq_of_lt hp]⟩

theorem monic_repr {p : Nat} (hp : 1<p) {a : List Nat} {n : Nat}
    (h : Degree p a n) (h1 : coeff a n%p=1) :
    ∃ d, d.length=n ∧ Reduced p d ∧ Congruent p a (d++[1]) := by
  refine ⟨lowCoeffs p a n,low_length p a n,low_reduced (by omega) a n,?_⟩
  intro i
  rw [low_spec]
  by_cases hi:i<n
  · simp [hi]
  · by_cases he:i=n
    · subst i; simp [h1,Nat.mod_eq_of_lt hp]
    · rw [if_neg hi,if_neg he]
      simpa using h.2 i (by omega)

theorem monic_congr {p : Nat} {a b : List Nat} (h : Congruent p a b) (ha : Monic p a) : Monic p b := by
  obtain ⟨n,hn,h1⟩:=ha
  exact ⟨n,degree_congr h hn,(h n).symm.trans h1⟩

theorem monic_nonzero {p : Nat} {a : List Nat} (h : Monic p a) : ¬Congruent p a [] := by
  obtain ⟨n,hn,_⟩:=h
  intro hz
  exact hn.1 (hz n)

theorem monic_mul {p : Nat} (hp : 1<p) {a b : List Nat} (ha : Monic p a) (hb : Monic p b) :
    Monic p (mul a b) := by
  obtain ⟨m,hm,h1⟩:=ha
  obtain ⟨n,hn,h2⟩:=hb
  obtain ⟨hh,hl⟩:=leading_product a b m n hm hn
  have htop : coeff (mul a b) (m+n)%p=1 := by
    rw [hl,Nat.mul_mod (coeff a m) (coeff b n),h1,h2,Nat.one_mul,Nat.mod_eq_of_lt hp]
  exact ⟨m+n,⟨by rw [htop]; decide,hh⟩,htop⟩

theorem monic_quotient {p : Nat} (hp : 1<p) {a b : List Nat}
    (ha : Monic p a) (hab : Monic p (mul a b)) : Monic p b := by
  have hb : ¬Congruent p b [] := by
    intro hz
    have hm := congruent_mul_right a hz
    exact monic_nonzero hab (congruent_trans hm (mul_zero p a))
  obtain ⟨n,hn⟩:=degree_exists b hb
  obtain ⟨m,hm,h1⟩:=ha
  obtain ⟨k,hk,h2⟩:=hab
  obtain ⟨hh,hl⟩:=leading_product a b m n hm hn
  have htop : coeff (mul a b) (m+n)%p=coeff b n%p := by
    rw [hl,Nat.mul_mod (coeff a m) (coeff b n),h1,Nat.one_mul,Nat.mod_mod]
  have hmn : Degree p (mul a b) (m+n) := ⟨by rw [htop];exact hn.1,hh⟩
  have he:=degree_unique hmn hk
  have h3 := htop
  rw [he,h2] at h3
  exact ⟨n,hn,h3.symm⟩

theorem normalize_lead {p : Nat} (hp : PrimeInverse.Prime p) {a : List Nat} {n : Nat}
    (ha : Degree p a n) :
    ∃ u : Nat, u<p ∧
      (u*(coeff a n))%p=1 ∧
      Monic p (scale u a) ∧ Degree p (scale u a) n := by
  have hpos : 0<p := by have :=hp.1; omega
  obtain ⟨u,hu,hui⟩ := PrimeInverse.inverse hp (a:=coeff a n%p)
    (by have :=ha.1; omega) (Nat.mod_lt _ hpos)
  have hu1 : (u*coeff a n)%p=1 := by
    rw [Nat.mul_mod u _,Nat.mod_eq_of_lt hu,Nat.mul_comm u _,hui]
  have htop : coeff (scale u a) n%p=1 := by rw [coeff_scale,hu1]
  have hd : Degree p (scale u a) n := by
    refine ⟨by rw [htop];decide,?_⟩
    intro i hi
    rw [coeff_scale,Nat.mul_mod u _,ha.2 _ hi,Nat.mul_zero,Nat.zero_mod]
  exact ⟨u,hu,hu1,⟨n,hd,htop⟩,hd⟩

theorem normalize_nonzero {p : Nat} (hp : PrimeInverse.Prime p) {a : List Nat}
    (ha : ¬Congruent p a []) :
    ∃ n u : Nat, ∃ d : List Nat, u<p ∧ d.length=n ∧ Reduced p d ∧
      Degree p a n ∧ Congruent p (scale u a) (d++[1]) := by
  obtain ⟨n,hn⟩:=degree_exists a ha
  obtain ⟨u,hu,hu1,hm,hd⟩:=normalize_lead hp hn
  have htop : coeff (scale u a) n%p=1 := by rw [coeff_scale,hu1]
  obtain ⟨d,hlen,hred,heq⟩:=monic_repr hp.1 hd htop
  exact ⟨n,u,d,hu,hlen,hred,hn,heq⟩

end LoomE3.Poly12.PolyMath

namespace LoomE3.Poly12.PolyMath

/-- Additive inverse of each residue. Outside the list coefficients remain zero. -/
def negN (p : Nat) (a : List Nat) : List Nat :=
  a.map (fun x=>(p-x%p)%p)

def subN (p : Nat) (a b : List Nat) : List Nat := add a (negN p b)

theorem coeff_neg (p : Nat) (a : List Nat) (i : Nat) :
    coeff (negN p a) i=(p-coeff a i%p)%p := by
  induction a generalizing i with
  | nil=>simp [negN,coeff]
  | cons a as ih=>
    cases i with
    | zero=>rfl
    | succ i=>exact ih i

theorem coeff_sub (p : Nat) (a b : List Nat) (i : Nat) :
    coeff (subN p a b) i=coeff a i+(p-coeff b i%p)%p := by
  rw [subN,coeff_add,coeff_neg]

theorem congruent_neg {p : Nat} {a b : List Nat} (h : Congruent p a b) :
    Congruent p (negN p a) (negN p b) := by
  intro i; rw [coeff_neg,coeff_neg,h i]

theorem congruent_sub {p : Nat} {a b c d : List Nat} (h : Congruent p a c) (k : Congruent p b d) :
    Congruent p (subN p a b) (subN p c d) :=
  congruent_add h (congruent_neg k)

theorem residue_add_neg {p : Nat} (hp : 0<p) (x : Nat) :
    (x+(p-x%p)%p)%p=0 := by
  have hlt:=Nat.mod_lt x hp
  rw [Nat.add_mod x _,Nat.mod_mod]
  have hsum : x%p+(p-x%p)=p := by omega
  have he := (Nat.add_mod (x%p) (p-x%p) p).symm
  simp only [Nat.mod_mod] at he
  rw [he,hsum,Nat.mod_self]

theorem add_neg {p : Nat} (hp : 0<p) (a : List Nat) :
    Congruent p (add a (negN p a)) [] := by
  intro i; rw [coeff_add,coeff_neg,residue_add_neg hp]; rfl

theorem neg_unique {p : Nat} (hp : 0<p) {a b : List Nat}
    (h : Congruent p (add a b) []) : Congruent p b (negN p a) := by
  intro i
  have h' := congruent_trans h (congruent_symm (add_neg hp a)) i
  rw [coeff_add,coeff_add] at h'
  exact mod_cancel_left hp h'

theorem add_sub_left {p : Nat} (hp : 0<p) (a b : List Nat) :
    Congruent p (subN p (add a b) a) b := by
  intro i
  rw [coeff_sub,coeff_add]
  have he : coeff a i+coeff b i+(p-coeff a i%p)%p =
      (coeff a i+(p-coeff a i%p)%p)+coeff b i := by omega
  rw [he,Nat.add_mod (coeff a i+(p-coeff a i%p)%p) (coeff b i) p,residue_add_neg hp]
  simp

theorem mul_neg {p : Nat} (hp : 0<p) (a b : List Nat) :
    Congruent p (mul a (negN p b)) (negN p (mul a b)) := by
  apply neg_unique hp
  have h1 := (mul_add_right_exact a b (negN p b)).mod p
  apply congruent_trans (congruent_symm h1)
  apply congruent_trans (congruent_mul_right a (add_neg hp b))
  exact mul_zero p a

theorem mul_sub {p : Nat} (hp : 0<p) (a b c : List Nat) :
    Congruent p (mul a (subN p b c)) (subN p (mul a b) (mul a c)) := by
  apply congruent_trans ((mul_add_right_exact a b (negN p c)).mod p)
  exact congruent_add (congruent_refl p (mul a b)) (mul_neg hp a c)

end LoomE3.Poly12.PolyMath

namespace LoomE3.Poly12.EuclidPrime
/-- Exactly the algebraic obligations needed by the Euclidean-divisibility proof.
    These are premises, not axioms. For polynomials they are discharged by
    formal coefficient arithmetic and division with invertible leading term. -/
structure Euclid (A : Type) where
  zero : A
  one : A
  add : A → A → A
  sub : A → A → A
  mul : A → A → A
  deg : A → Nat
  mul_comm : ∀ x y, mul x y=mul y x
  mul_assoc : ∀ x y z, mul (mul x y) z=mul x (mul y z)
  mul_one : ∀ x, mul x one=x
  mul_zero : ∀ x, mul x zero=zero
  add_zero : ∀ x, add x zero=x
  mul_add : ∀ x y z, mul x (add y z)=add (mul x y) (mul x z)
  mul_sub : ∀ x y z, mul x (sub y z)=sub (mul x y) (mul x z)
  add_sub_left : ∀ x y, sub (add x y) x=y
  division : ∀ a b, b≠zero → ∃ q r, a=add (mul b q) r ∧ (r=zero ∨ deg r<deg b)

variable {A:Type} (R:Euclid A)
def Dvd (a b:A) : Prop := ∃ t, b=R.mul a t
def Unit (a:A) : Prop := ∃ t, R.mul a t=R.one
def Irred (a:A) : Prop :=
  a≠R.zero ∧ ¬Unit R a ∧ ∀ b c, a=R.mul b c → Unit R b ∨ Unit R c

theorem dvd_refl (a:A) : Dvd R a a := ⟨R.one,(R.mul_one a).symm⟩
theorem dvd_zero (a:A) : Dvd R a R.zero := ⟨R.zero,(R.mul_zero a).symm⟩
theorem dvd_trans {a b c:A} (h:Dvd R a b) (k:Dvd R b c) : Dvd R a c := by
  rcases h with ⟨u,rfl⟩
  rcases k with ⟨v,rfl⟩
  exact ⟨R.mul u v,R.mul_assoc a u v⟩
theorem dvd_mul_right {a b:A} (c:A) (h:Dvd R a b) : Dvd R a (R.mul b c) := by
  rcases h with ⟨u,rfl⟩
  exact ⟨R.mul u c,R.mul_assoc a u c⟩
theorem dvd_mul_left {a b:A} (c:A) (h:Dvd R a b) : Dvd R a (R.mul c b) := by
  rw [R.mul_comm c b]; exact dvd_mul_right R c h
theorem dvd_add {a b c:A} (h:Dvd R a b) (k:Dvd R a c) : Dvd R a (R.add b c) := by
  rcases h with ⟨u,rfl⟩
  rcases k with ⟨v,rfl⟩
  exact ⟨R.add u v,(R.mul_add a u v).symm⟩
theorem dvd_sub {a b c:A} (h:Dvd R a b) (k:Dvd R a c) : Dvd R a (R.sub b c) := by
  rcases h with ⟨u,rfl⟩
  rcases k with ⟨v,rfl⟩
  exact ⟨R.sub u v,(R.mul_sub a u v).symm⟩

/-- Euclidean gcd with a scaled common divisor property. This replaces the
    usual explicit Bezout coefficients. It yields exactly what is needed by
    irreducible-divides-product, without unique factorization. -/
theorem gcdScaled (a b : A) :
    ∃ d, Dvd R d a ∧ Dvd R d b ∧
      ∀ (s t:A), Dvd R t (R.mul s a) → Dvd R t (R.mul s b) → Dvd R t (R.mul s d) := by
  classical
  by_cases h:b=R.zero
  · subst b
    exact ⟨a,dvd_refl R a,dvd_zero R a,fun _ _ h _ => h⟩
  · rcases R.division a b h with ⟨q,r,ha,hr⟩
    rcases hr with hr|hr
    · subst r
      have hd : Dvd R b a := ⟨q,by rw [ha,R.add_zero]⟩
      exact ⟨b,hd,dvd_refl R b,fun _ _ _ h => h⟩
    · rcases gcdScaled b r with ⟨d,hb,hrd,hscaled⟩
      have hda : Dvd R d a := by rw [ha]; exact dvd_add R (dvd_mul_right R q hb) hrd
      refine ⟨d,hda,hb,?_⟩
      intro s t hsa hsb
      have hfirst : Dvd R t (R.mul s (R.mul b q)) := by
        rw [←R.mul_assoc]; exact dvd_mul_right R q hsb
      have hrem : R.mul s r=R.sub (R.mul s a) (R.mul s (R.mul b q)) := by
        rw [ha,R.mul_add,R.add_sub_left]
      exact hscaled s t hsb (hrem ▸ dvd_sub R hsa hfirst)
termination_by R.deg b
decreasing_by exact hr

/-- Euclid's lemma for irreducible elements, assuming the supplied division
    algorithm. No product factorization existence or uniqueness premise. -/
theorem irreducible_prime {p a b:A} (hp:Irred R p) (h:Dvd R p (R.mul a b)) :
    Dvd R p a ∨ Dvd R p b := by
  rcases gcdScaled R p a with ⟨d,hdp,hda,hs⟩
  rcases hdp with ⟨k,hpk⟩
  rcases hp.2.2 d k hpk with hdunit|hkunit
  · right
    rcases hdunit with ⟨u,hu⟩
    have h1 : Dvd R p (R.mul b p) := dvd_mul_left R b (dvd_refl R p)
    have h2 : Dvd R p (R.mul b a) := by rw [R.mul_comm]; exact h
    have h3 := hs b p h1 h2
    have h4 := dvd_mul_right R u h3
    rw [R.mul_assoc,hu,R.mul_one] at h4
    exact h4
  · left
    rcases hkunit with ⟨u,hu⟩
    have hpd : Dvd R p d := ⟨u,by rw [hpk,R.mul_assoc,hu,R.mul_one]⟩
    exact dvd_trans R hpd hda

end LoomE3.Poly12.EuclidPrime

namespace LoomE3.Poly12.SubsetDegrees
open EuclidPrime

/-- Additional hypotheses solely for the monic degree-peeling step.
    The Euclidean-prime lemma is supplied by EuclidPrime. -/
structure MonicDomain (A:Type) where
  R : Euclid A
  monic : A → Prop
  monic_one : monic R.one
  monic_mul : ∀ a b, monic a → monic b → monic (R.mul a b)
  monic_quotient : ∀ a b, monic a → monic (R.mul a b) → monic b
  cancel_left : ∀ a b c, monic a → R.mul a b=R.mul a c → b=c
  degree_mul : ∀ a b, monic a → monic b → R.deg (R.mul a b)=R.deg a+R.deg b
  degree_one : R.deg R.one=0

variable {A:Type} (M:MonicDomain A)

def prod : List A → A
  | [] => M.R.one
  | a::as => M.R.mul a (prod as)

inductive Chosen : List Nat → Nat → Prop
  | nil : Chosen [] 0
  | skip {d ds k} : Chosen ds k → Chosen (d::ds) k
  | take {d ds k} : Chosen ds k → Chosen (d::ds) (d+k)

/-- No uniqueness of factorization, no factorization of g, no distinctness of
    the supplied list. Cancellation peels precisely one written occurrence. -/
theorem degree_of_divisor (fs:List A) (g h:A)
    (hf:∀ a∈fs, M.monic a ∧ Irred M.R a)
    (hg:M.monic g) (hh:M.monic h)
    (he:prod M fs=M.R.mul g h) :
    Chosen (fs.map M.R.deg) (M.R.deg g) := by
  induction fs generalizing g h with
  | nil =>
    have hp:= M.degree_mul g h hg hh
    rw [←he,prod,M.degree_one] at hp
    have hz : M.R.deg g=0 := by omega
    rw [hz]
    exact .nil
  | cons a as ih =>
    have ha := hf a (by simp)
    have htail : ∀ a∈as,M.monic a ∧ Irred M.R a := fun d hd => hf d (List.mem_cons_of_mem a hd)
    have hd : Dvd M.R a (M.R.mul g h) := ⟨prod M as,he.symm⟩
    rcases irreducible_prime M.R ha.2 hd with hga|hha
    · rcases hga with ⟨q,hq⟩
      have hqm : M.monic q := M.monic_quotient a q ha.1 (hq ▸ hg)
      have he' : prod M as=M.R.mul q h := by
        apply M.cancel_left a _ _ ha.1
        rw [← M.R.mul_assoc,← hq]
        exact he
      have hi := ih q h htail hqm hh he'
      have hgdeg : M.R.deg g=M.R.deg a+M.R.deg q := hq ▸ M.degree_mul a q ha.1 hqm
      rw [hgdeg]
      exact .take hi
    · rcases hha with ⟨q,hq⟩
      have hqm : M.monic q := M.monic_quotient a q ha.1 (hq ▸ hh)
      have he' : prod M as=M.R.mul g q := by
        apply M.cancel_left a _ _ ha.1
        rw [← M.R.mul_assoc,M.R.mul_comm a g,M.R.mul_assoc,← hq]
        exact he
      exact .skip (ih g q htail hg hqm he')

end LoomE3.Poly12.SubsetDegrees

namespace LoomE3.Poly12.PolyMath
/-- Canonical representative: reduce every coefficient and strip only high zeros. -/
def normal (p:Nat) : List Nat → List Nat
  | [] => []
  | a::as =>
    let t:=normal p as
    if a%p=0 ∧ t=[] then [] else (a%p)::t

theorem coeff_normal (p:Nat) (a:List Nat) (i:Nat) :
    coeff (normal p a) i=coeff a i%p := by
  induction a generalizing i with
  | nil => simp [normal,coeff]
  | cons a as ih =>
    rw [normal]
    split
    · rename_i h
      rcases h with ⟨ha,ht⟩
      cases i with
      | zero => simp [coeff,ha]
      | succ i => change coeff [] (i+1)=coeff as i%p
                  rw [←ih i,ht]; rfl
    · cases i <;> simp [coeff,ih]

theorem normal_congruent (p:Nat) (a:List Nat) : Congruent p a (normal p a) := by
  intro i
  rw [coeff_normal,Nat.mod_mod]

theorem normal_zero {p:Nat} (a:List Nat) (h:Congruent p a []) : normal p a=[] := by
  induction a with
  | nil => rfl
  | cons a as ih =>
    have hh : a%p=0 := h 0
    have ht : Congruent p as [] := fun i => h (i+1)
    simp [normal,hh,ih ht]

theorem normal_eq {p:Nat} {a b:List Nat} (h:Congruent p a b) : normal p a=normal p b := by
  induction a generalizing b with
  | nil => exact (normal_zero b (congruent_symm h)).symm
  | cons a as ih =>
    cases b with
    | nil => exact normal_zero (a::as) h
    | cons b bs =>
      have hh : a%p=b%p := h 0
      have ht : Congruent p as bs := fun i=>h (i+1)
      simp [normal,hh,ih ht]

theorem normal_reduced {p:Nat} (hp:0<p) (a:List Nat) : Reduced p (normal p a) := by
  induction a with
  | nil => simp [normal,Reduced]
  | cons a as ih =>
    rw [normal]
    split
    · simp [Reduced]
    · intro x hx
      rcases List.mem_cons.mp hx with rfl|hh
      · exact Nat.mod_lt _ hp
      · exact ih _ hh

theorem normal_length_le (p:Nat) (a:List Nat) : (normal p a).length≤a.length := by
  induction a with
  | nil => simp [normal]
  | cons a as ih =>
    rw [normal]
    split <;> simp [ih]

theorem normal_last_nonzero {p:Nat} (a:List Nat) (h:normal p a≠[]) :
    (normal p a).getLastD 0 ≠ 0 := by
  induction a with
  | nil => simp [normal] at h
  | cons a as ih =>
    rw [normal] at h ⊢
    split
    · rename_i hh
      simp [hh] at h
    · rename_i hnot
      cases ht:normal p as with
      | nil => simp [ht] at hnot; simpa [ht] using hnot
      | cons t ts => simpa [ht,List.getLastD] using ih (by simp [ht])

theorem normal_idem (p:Nat) (a:List Nat) : normal p (normal p a)=normal p a :=
  normal_eq (congruent_symm (normal_congruent p a))

theorem coeff_last (a:List Nat) (ha:a≠[]) : coeff a (a.length-1)=a.getLastD 0 := by
  induction a with
  | nil => contradiction
  | cons a as ih =>
    cases as with
    | nil => rfl
    | cons b bs =>
      have e : (a::b::bs : List Nat).length-1 = (b::bs : List Nat).length-1+1 := by simp
      rw [e]
      exact ih (by simp)

end LoomE3.Poly12.PolyMath

namespace LoomE3.Poly12.PolyMath
/-- A canonical finite residue polynomial, not a polynomial function. -/
def P (p:Nat) := {a : List Nat // normal p a=a}
def mk (p:Nat) (a:List Nat) : P p := ⟨normal p a,normal_idem p a⟩
theorem mk_val {p:Nat} (a:P p) : mk p a.val=a := Subtype.ext a.property
theorem mk_surj {p:Nat} (a:P p) : ∃ x:List Nat, a=mk p x := ⟨a.val,(mk_val a).symm⟩
theorem mk_eq {p:Nat} {a b:List Nat} : mk p a=mk p b ↔ Congruent p a b := by
  constructor
  · intro h
    have hh : normal p a=normal p b := congrArg Subtype.val h
    exact congruent_trans (normal_congruent p a) (hh ▸ congruent_symm (normal_congruent p b))
  · intro h
    exact Subtype.ext (normal_eq h)

def zeroQ (p:Nat) : P p := mk p []
def oneQ (p:Nat) : P p := mk p [1]
def addQ {p:Nat} (a b:P p) : P p := mk p (add a.val b.val)
def mulQ {p:Nat} (a b:P p) : P p := mk p (mul a.val b.val)
def degQ {p:Nat} (a:P p) : Nat := a.val.length-1
def monicQ {p:Nat} (a:P p) : Prop := Monic p a.val

theorem add_mk {p:Nat} (a b:List Nat) : addQ (mk p a) (mk p b)=mk p (add a b) := by
  exact mk_eq.mpr (congruent_add (congruent_symm (normal_congruent p a)) (congruent_symm (normal_congruent p b)))
theorem mul_mk {p:Nat} (a b:List Nat) : mulQ (mk p a) (mk p b)=mk p (mul a b) := by
  exact mk_eq.mpr (congruent_mul_both (congruent_symm (normal_congruent p a)) (congruent_symm (normal_congruent p b)))
theorem monic_mk {p:Nat} (a:List Nat) : monicQ (mk p a) ↔ Monic p a := by
  exact ⟨monic_congr (congruent_symm (normal_congruent p a)),monic_congr (normal_congruent p a)⟩

theorem degree_normal {p:Nat} (hp:0<p) {a:List Nat} (ha:¬Congruent p a []) :
    Degree p (normal p a) ((normal p a).length-1) := by
  have hne : normal p a≠[] := by
    intro h
    exact ha (h ▸ normal_congruent p a)
  have htop := normal_last_nonzero a hne
  have hr := normal_reduced hp a
  have hmem : (normal p a).getLastD 0∈normal p a := by
    cases hh:normal p a with
    | nil => exact False.elim (hne hh)
    | cons x xs => simpa [List.getLastD] using List.getLast_mem (l:=x::xs) (by simp)
  refine ⟨?_,?_⟩
  · rw [coeff_last _ hne,Nat.mod_eq_of_lt (hr _ hmem)]
    exact htop
  · intro i hi
    have hlen : (normal p a).length≤i := by omega
    rw [coeff_ge_length hlen,Nat.zero_mod]

theorem deg_mk {p:Nat} (hp:0<p) {a:List Nat} {n:Nat} (h:Degree p a n) : degQ (mk p a)=n := by
  have hne : ¬Congruent p a [] := fun h0=>h.1 (h0 n)
  exact degree_unique (degree_normal hp hne) (degree_congr (normal_congruent p a) h)

theorem degree_of_monic {p:Nat} (hp:0<p) {a:List Nat} (ha:Monic p a) :
    Degree p a (degQ (mk p a)) := by
  obtain ⟨n,hn,_⟩:=ha
  rwa [deg_mk hp hn]

theorem add_zeroQ {p:Nat} (x:P p) : addQ x (zeroQ p)=x := by
  obtain ⟨a,rfl⟩:=mk_surj x
  rw [zeroQ,add_mk]
  exact mk_eq.mpr (fun i=>by simp [coeff_add,coeff])
theorem mul_zeroQ {p:Nat} (x:P p) : mulQ x (zeroQ p)=zeroQ p := by
  obtain ⟨a,rfl⟩:=mk_surj x
  rw [zeroQ,mul_mk]
  exact mk_eq.mpr (mul_zero p a)
theorem mul_oneQ {p:Nat} (x:P p) : mulQ x (oneQ p)=x := by
  obtain ⟨a,rfl⟩:=mk_surj x
  rw [oneQ,mul_mk]
  exact mk_eq.mpr (mul_one p a)
theorem mul_commQ {p:Nat} (x y:P p) : mulQ x y=mulQ y x := by
  obtain ⟨a,rfl⟩:=mk_surj x
  obtain ⟨b,rfl⟩:=mk_surj y
  rw [mul_mk,mul_mk]
  exact mk_eq.mpr (mul_comm p a b)
theorem mul_assocQ {p:Nat} (x y z:P p) : mulQ (mulQ x y) z=mulQ x (mulQ y z) := by
  obtain ⟨a,rfl⟩:=mk_surj x
  obtain ⟨b,rfl⟩:=mk_surj y
  obtain ⟨c,rfl⟩:=mk_surj z
  repeat rw [mul_mk]
  exact mk_eq.mpr (mul_assoc p a b c)
theorem mul_addQ {p:Nat} (x y z:P p) : mulQ x (addQ y z)=addQ (mulQ x y) (mulQ x z) := by
  obtain ⟨a,rfl⟩:=mk_surj x
  obtain ⟨b,rfl⟩:=mk_surj y
  obtain ⟨c,rfl⟩:=mk_surj z
  repeat first | rw [add_mk] | rw [mul_mk]
  exact mk_eq.mpr ((mul_add_right_exact a b c).mod p)

theorem monic_oneQ {p:Nat} (hp:1<p) : monicQ (oneQ p) :=
  (monic_mk [1]).mpr (monic_literal hp [])
theorem monic_mulQ {p:Nat} (hp:1<p) (a b:P p)
    (ha:monicQ a) (hb:monicQ b) : monicQ (mulQ a b) := by
  obtain ⟨a,rfl⟩:=mk_surj a
  obtain ⟨b,rfl⟩:=mk_surj b
  rw [mul_mk,monic_mk]
  exact monic_mul hp ((monic_mk a).mp ha) ((monic_mk b).mp hb)
theorem monic_quotientQ {p:Nat} (hp:1<p) (a b:P p)
    (ha:monicQ a) (hab:monicQ (mulQ a b)) : monicQ b := by
  obtain ⟨a,rfl⟩:=mk_surj a
  obtain ⟨b,rfl⟩:=mk_surj b
  rw [mul_mk,monic_mk] at hab
  exact (monic_mk b).mpr (monic_quotient hp ((monic_mk a).mp ha) hab)
theorem degree_oneQ {p:Nat} (hp:1<p) : degQ (oneQ p)=0 :=
  deg_mk (by omega) (degree_monic hp [])
theorem degree_mulQ {p:Nat} (hp:PrimeInverse.Prime p) (a b:P p)
    (ha:monicQ a) (hb:monicQ b) : degQ (mulQ a b)=degQ a+degQ b := by
  have hp0 : 0<p := by have:=hp.1;omega
  obtain ⟨a,rfl⟩:=mk_surj a
  obtain ⟨b,rfl⟩:=mk_surj b
  rw [mul_mk]
  exact deg_mk hp0 (degree_mul hp (degree_of_monic hp0 ((monic_mk a).mp ha)) (degree_of_monic hp0 ((monic_mk b).mp hb)))

theorem cancel_leftQ {p:Nat} (hp:1<p) (a b c:P p) (ha:monicQ a)
    (h:mulQ a b=mulQ a c) : b=c := by
  obtain ⟨a,rfl⟩:=mk_surj a
  obtain ⟨b,rfl⟩:=mk_surj b
  obtain ⟨c,rfl⟩:=mk_surj c
  rw [mul_mk,mul_mk] at h
  obtain ⟨n,hn,ht⟩ := (monic_mk a).mp ha
  obtain ⟨d,_,_,he⟩:= monic_repr hp hn ht
  have h1 : Congruent p (mul (d++[1]) b) (mul (d++[1]) c) :=
    congruent_trans (congruent_mul (congruent_symm he) b)
      (congruent_trans (mk_eq.mp h) (congruent_mul he c))
  exact mk_eq.mpr (monic_cancel_left (by omega) d h1)

-- Turning division by a normalized monic associate into division by b.
theorem mul_associate {p u:Nat} {b d q:List Nat} (h:Congruent p (scale u b) d) :
    Congruent p (mul q d) (mul b (scale u q)) := by
  apply congruent_trans (congruent_mul_right q (congruent_symm h))
  exact congruent_trans ((mul_scale_right_exact u q b).mod p)
    (congruent_trans (congruent_scale (mul_comm p q b)) (congruent_symm ((mul_scale_right_exact u b q).mod p)))

theorem divisionQ {p:Nat} (hp:PrimeInverse.Prime p) (a b:P p) (hb:b≠zeroQ p) :
    ∃ q r, a=addQ (mulQ b q) r ∧ (r=zeroQ p ∨ degQ r<degQ b) := by
  have hp0 : 0<p := by have:=hp.1;omega
  obtain ⟨b,rfl⟩:=mk_surj b
  have hn : ¬Congruent p b [] := fun he=>hb (mk_eq.mpr he)
  obtain ⟨n,u,d,hu,hlen,hrd,hdeg,he⟩:=normalize_nonzero hp hn
  have hdegB : degQ (mk p b)=n := deg_mk hp0 hdeg
  let f := a.val
  have hfa : Reduced p f := by
    change Reduced p a.val
    rw [←a.property]
    exact normal_reduced hp0 _
  have hae : a=mk p f := (mk_val a).symm
  by_cases hd:d=[]
  · subst d
    refine ⟨mk p (scale u f),zeroQ p,?_,.inl rfl⟩
    rw [hae,mul_mk,add_zeroQ]
    exact mk_eq.mpr (congruent_trans (congruent_symm (mul_one p f))
      (mul_associate (q:=f) he))
  · obtain ⟨q,hq⟩:=horner_decomp hp0 d f hd hfa
    let r := remN p d f
    refine ⟨mk p (scale u q),mk p r,?_,?_⟩
    · rw [hae,mul_mk,add_mk]
      exact mk_eq.mpr (congruent_trans hq (congruent_add (mul_associate (q:=q) he) (congruent_refl p r)))
    · by_cases hr:Congruent p r []
      · exact .inl (mk_eq.mpr hr)
      · right
        rw [hdegB]
        have hlen' := normal_length_le p r
        have hrlen : r.length=d.length := rem_length p d f
        have hnonempty : normal p r≠[] := fun h=>hr (h ▸ normal_congruent p r)
        have hpLen : 0<(normal p r).length := by cases hh:normal p r <;> simp_all
        change (normal p r).length-1<n
        omega

end LoomE3.Poly12.PolyMath

namespace LoomE3.Poly12.PolyMath
open EuclidPrime SubsetDegrees

def subQ {p:Nat} (a b:P p) : P p := mk p (subN p a.val b.val)
theorem sub_mk {p:Nat} (a b:List Nat) : subQ (mk p a) (mk p b)=mk p (subN p a b) :=
  mk_eq.mpr (congruent_sub (congruent_symm (normal_congruent p a)) (congruent_symm (normal_congruent p b)))
theorem add_sub_leftQ {p:Nat} (hp:0<p) (a b:P p) : subQ (addQ a b) a=b := by
  obtain ⟨a,rfl⟩:=mk_surj a
  obtain ⟨b,rfl⟩:=mk_surj b
  rw [add_mk,sub_mk]
  exact mk_eq.mpr (add_sub_left hp a b)
theorem mul_subQ {p:Nat} (hp:0<p) (a b c:P p) : mulQ a (subQ b c)=subQ (mulQ a b) (mulQ a c) := by
  obtain ⟨a,rfl⟩:=mk_surj a
  obtain ⟨b,rfl⟩:=mk_surj b
  obtain ⟨c,rfl⟩:=mk_surj c
  repeat first | rw [sub_mk] | rw [mul_mk]
  exact mk_eq.mpr (mul_sub hp a b c)

/-- Actual canonical coefficient-polynomial instance. All Euclid fields
    discharged: no polynomial ring axioms added. -/
def euclid {p:Nat} (hp:PrimeInverse.Prime p) : Euclid (P p) :=
  { zero:=zeroQ p, one:=oneQ p, add:=addQ,sub:=subQ,mul:=mulQ,deg:=degQ
    mul_comm:=mul_commQ, mul_assoc:=mul_assocQ, mul_one:=mul_oneQ,mul_zero:=mul_zeroQ
    add_zero:=add_zeroQ,mul_add:=mul_addQ,mul_sub:=mul_subQ (by have:=hp.1;omega)
    add_sub_left:=add_sub_leftQ (by have:=hp.1;omega)
    division:=divisionQ hp }
def domain {p:Nat} (hp:PrimeInverse.Prime p) : MonicDomain (P p) :=
  { R:=euclid hp,monic:=monicQ,monic_one:=monic_oneQ hp.1,
    monic_mul:=monic_mulQ hp.1,monic_quotient:=monic_quotientQ hp.1,
    cancel_left:=cancel_leftQ hp.1,degree_mul:=degree_mulQ hp,degree_one:=degree_oneQ hp.1 }

theorem mul_scalar (p u:Nat) (a:List Nat) : Congruent p (mul a [u]) (scale u a) := by
  intro i
  have h:=mul_comm_exact a [u] i
  rw [h,coeff_mul_cons,coeff_scale]
  cases i <;> simp [coeff,mul]
  
theorem degree_monic_list {p:Nat} (hp:1<p) (a:List Nat) (hn:a≠[])
    (hl:a.getLastD 0=1) : Degree p a (a.length-1) := by
  refine ⟨?_,?_⟩
  · rw [coeff_last _ hn,hl,Nat.mod_eq_of_lt hp]; decide
  · intro i hi
    have hlen : a.length≤i := by omega
    rw [coeff_ge_length hlen,Nat.zero_mod]
theorem monic_list {p:Nat} (hp:1<p) (a:List Nat) (hn:a≠[]) (hl:a.getLastD 0=1) :
    Monic p a :=
  ⟨a.length-1,degree_monic_list hp a hn hl,by rw [coeff_last _ hn,hl,Nat.mod_eq_of_lt hp]⟩

theorem nonzero_mk {p:Nat} {a:List Nat} : mk p a ≠ zeroQ p ↔ ¬Congruent p a [] := by
  change (¬mk p a=mk p []) ↔ ¬Congruent p a []
  exact not_congr mk_eq
theorem degree_nonzeroQ {p:Nat} (hp:0<p) (a:P p) (ha:a≠zeroQ p) :
    Degree p a.val (degQ a) := by
  have hne : ¬Congruent p a.val [] := fun h=>ha ((mk_val a).symm.trans (mk_eq.mpr h))
  have hd := degree_normal hp hne
  simpa only [a.property,degQ] using hd
theorem deg_mul_nonzeroQ {p:Nat} (hp:PrimeInverse.Prime p) (a b:P p)
    (ha:a≠zeroQ p) (hb:b≠zeroQ p) :
    degQ (mulQ a b)=degQ a+degQ b := by
  have hp0 : 0<p := by have:=hp.1;omega
  exact deg_mk hp0 (degree_mul hp (degree_nonzeroQ hp0 a ha) (degree_nonzeroQ hp0 b hb))

theorem unit_if_degree_zero {p:Nat} (hp:PrimeInverse.Prime p) (a:P p)
    (hn:a≠zeroQ p) (hd:degQ a=0) : Unit (euclid hp) a := by
  obtain ⟨a,rfl⟩:=mk_surj a
  obtain ⟨n,u,d,_,hlen,_,hdeg,he⟩:=normalize_nonzero hp ((nonzero_mk).mp hn)
  have hn0 : n=0 := by
    have h := deg_mk (by have:=hp.1;omega) hdeg
    omega
  have hd0 : d=[] := List.length_eq_zero_iff.mp (hlen.trans hn0)
  subst d
  refine ⟨mk p [u],?_⟩
  change mulQ (mk p a) (mk p [u])=oneQ p
  rw [mul_mk,oneQ]
  exact mk_eq.mpr (congruent_trans (mul_scalar p u a) he)

theorem not_unit_pos_degree {p:Nat} (hp:PrimeInverse.Prime p) (a:P p)
    (ha:0<degQ a) : ¬Unit (euclid hp) a := by
  intro h
  obtain ⟨u,hu⟩:=h
  change mulQ a u=oneQ p at hu
  have hone : oneQ p≠zeroQ p := by
    exact (nonzero_mk).mpr (fun h0=>monic_nonzero (monic_literal hp.1 []) h0)
  have hna : a≠zeroQ p := by
    intro h
    rw [h,mul_commQ,mul_zeroQ] at hu
    exact hone hu.symm
  have hnu : u≠zeroQ p := by
    intro h
    rw [h,mul_zeroQ] at hu
    exact hone hu.symm
  have hdeg:=deg_mul_nonzeroQ hp a u hna hnu
  rw [hu,degree_oneQ hp.1] at hdeg
  omega

/-- Normalize a nonzero factor b and absorb the inverse scalar into c. -/
theorem monic_associate_factor {p:Nat} (hp:PrimeInverse.Prime p) (b c:List Nat) {n:Nat}
    (hb:Degree p b n) :
    ∃ d:List Nat,d.length=n ∧ Reduced p d ∧ Factor p (mul b c) (d++[1]) := by
  have hb0 : ¬Congruent p b [] := fun h=>hb.1 (h n)
  obtain ⟨m,u,d,hu,hlen,hr,hm,he⟩:=normalize_nonzero hp hb0
  have hmn := degree_unique hm hb
  refine ⟨d,hlen.trans hmn,hr,?_⟩
  have hu0 : 0<u := by
    by_cases hz:u=0
    · subst u
      have h := he d.length
      rw [coeff_scale,Nat.zero_mul,Nat.zero_mod,coeff_append_one,Nat.mod_eq_of_lt hp.1] at h
      contradiction
    · omega
  obtain ⟨v,hv,hinv⟩:=PrimeInverse.inverse hp hu0 hu
  have hrec : Congruent p b (scale v (d++[1])) := by
    apply congruent_trans (b:=scale v (scale u b)) ?_ (congruent_scale he)
    intro i
    rw [coeff_scale,coeff_scale,←Nat.mul_assoc,Nat.mul_mod (v*u) _,Nat.mul_comm v u,hinv,Nat.one_mul,Nat.mod_mod]
  have hh := congruent_mul hrec c
  refine ⟨scale v c,?_⟩
  apply congruent_trans hh
  apply congruent_trans ((mul_scale_left_exact v (d++[1]) c).mod p)
  apply congruent_trans (congruent_symm ((mul_scale_right_exact v (d++[1]) c).mod p))
  exact mul_comm p (d++[1]) (scale v c)

/-- A monic list of positive degree with no reduced monic divisor of
    positive degree at most half is irreducible in the actual Euclidean
    coefficient-polynomial domain. -/
theorem monic_irred_of_noSmall {p:Nat} (hp:PrimeInverse.Prime p) (f:List Nat)
    (hflen:2≤f.length) (hf:f.getLastD 0=1)
    (hsmall:∀d:List Nat,0<d.length→2*d.length≤f.length-1→Reduced p d→¬Factor p f (d++[1])) :
    Irred (euclid hp) (mk p f) := by
  have hfd := degree_monic_list hp.1 f (by intro h; simp [h] at hflen) hf
  have hp0 : 0<p := by have:=hp.1;omega
  have hdegF := deg_mk hp0 hfd
  have hnon : mk p f≠zeroQ p := (nonzero_mk).mpr (fun h=>hfd.1 (h _))
  refine ⟨hnon,not_unit_pos_degree hp _ (by omega),?_⟩
  intro a b he
  change mk p f=mulQ a b at he
  have ha : a≠zeroQ p := by
    intro hz
    rw [hz,mul_commQ,mul_zeroQ] at he
    exact hnon he
  have hb : b≠zeroQ p := by
    intro hz
    rw [hz,mul_zeroQ] at he
    exact hnon he
  by_cases hda:degQ a=0
  · exact .inl (unit_if_degree_zero hp a ha hda)
  by_cases hdb:degQ b=0
  · exact .inr (unit_if_degree_zero hp b hb hdb)
  exfalso
  have hdeg := deg_mul_nonzeroQ hp a b ha hb
  rw [←he] at hdeg
  obtain ⟨a,rfl⟩:=mk_surj a
  obtain ⟨b,rfl⟩:=mk_surj b
  rw [mul_mk] at he
  have hdA:=degree_nonzeroQ hp0 (mk p a) ha
  have hdB:=degree_nonzeroQ hp0 (mk p b) hb
  have hA:Degree p a (degQ (mk p a)) := degree_congr (congruent_symm (normal_congruent p a)) hdA
  have hB:Degree p b (degQ (mk p b)) := degree_congr (congruent_symm (normal_congruent p b)) hdB
  by_cases hle:degQ (mk p a) ≤ degQ (mk p b)
  · obtain ⟨d,hlen,hr,q,hq⟩:=monic_associate_factor hp a b hA
    exact hsmall d (by omega) (by omega) hr ⟨q,congruent_trans (mk_eq.mp he) hq⟩
  · obtain ⟨d,hlen,hr,q,hq⟩:=monic_associate_factor hp b a hB
    exact hsmall d (by omega) (by omega) hr ⟨q,congruent_trans (mk_eq.mp he) (congruent_trans (mul_comm p a b) hq)⟩

end LoomE3.Poly12.PolyMath

