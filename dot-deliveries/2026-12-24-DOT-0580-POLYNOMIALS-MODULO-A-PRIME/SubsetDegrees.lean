import EuclidPrime
namespace SubsetDegrees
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

theorem chosen_zero (ds:List Nat) : Chosen ds 0 := by
  induction ds with
  | nil => exact .nil
  | cons d ds ih => exact .skip ih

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

/-- The row intersection implication, abstracted from any programming language.
    Every small proper integer divisor supplied by the reduction premise gives
    a degree in every row; the exclusion premise makes that impossible. -/
theorem exclude_rows {B:Type} (rows:List B) (allow:B→Nat→Prop)
    (n:Nat) (reducible:Prop)
    (small:reducible → ∃ k, 0<k ∧ 2*k≤n ∧ ∀ r∈rows,allow r k)
    (excluded:∀ k,0<k→2*k≤n→¬(∀r∈rows,allow r k)) :
    ¬reducible := by
  intro h
  rcases small h with ⟨k,hk,hn,ha⟩
  exact excluded k hk hn ha
#print axioms degree_of_divisor
#print axioms exclude_rows
end SubsetDegrees
