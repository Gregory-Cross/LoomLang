import Shelf.Poly.PolyConverse
import PrimeInverse
namespace PolyMath

/-- Formal exact coefficient equality, allowing trailing zero storage. -/
def EqP (a b : List Nat) : Prop := ∀ i, coeff a i=coeff b i

theorem EqP.refl (a : List Nat) : EqP a a := fun _=>rfl
theorem EqP.symm {a b : List Nat} (h : EqP a b) : EqP b a := fun i=>(h i).symm
theorem EqP.trans {a b c : List Nat} (h : EqP a b) (k : EqP b c) : EqP a c := fun i=>(h i).trans (k i)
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

theorem mul_add_left_exact (a b c : List Nat) : EqP (mul (add a b) c) (add (mul a c) (mul b c)) := by
  intro i; simp [coeff_mul,coeff_add,conv_add_left]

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

theorem mul_subtract_mod {p : Nat} (hp : 0<p) {a b c : List Nat} (h : Congruent p (add a b) (add a c)) :
    Congruent p b c := by
  intro i
  have hi:=h i
  simp only [coeff_add] at hi
  exact mod_cancel_left hp hi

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

theorem degree_mul_monic {p : Nat} (hp : 1<p) {a : List Nat} {m : Nat} (d : List Nat)
    (ha : Degree p a m) : Degree p (mul a (d++[1])) (m+d.length) := by
  obtain ⟨hh,hl⟩:=leading_product a (d++[1]) m d.length ha (degree_monic hp d)
  refine ⟨?_,hh⟩
  simpa [hl,coeff_append_one] using ha.1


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

theorem quotient_normalized {p : Nat} (hp : 1<p) {a d : List Nat}
    (ha : Monic p a) (hd : Monic p d) (h : Factor p a d) :
    ∃ q : List Nat, Reduced p q ∧ Congruent p a (mul (q++[1]) d) := by
  obtain ⟨q,hq⟩:=h
  have hmul := monic_congr hq ha
  have hmul' := monic_congr (mul_comm p q d) hmul
  obtain ⟨n,hn,hq1⟩:=monic_quotient hp hd hmul'
  obtain ⟨l,hl,hlred,hleq⟩:=monic_repr hp hn hq1
  exact ⟨l,hlred,congruent_trans hq (congruent_mul hleq d)⟩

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

#print axioms mul_comm_exact
#print axioms mul_assoc_exact
#print axioms leading_product
#print axioms degree_mul
#print axioms monic_cancel
#print axioms quotient_normalized
#print axioms normalize_nonzero
end PolyMath
