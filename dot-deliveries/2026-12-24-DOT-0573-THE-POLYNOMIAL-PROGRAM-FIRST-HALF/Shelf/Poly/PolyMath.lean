import Init
namespace PolyMath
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

#print axioms horner_decomp
#print axioms horner_factor
#print axioms degree_monic
end PolyMath
