import Refutation660
namespace Schur664
open Refutation660

def Schur (n c : Nat) : Prop :=
  ∀ f : Nat → Nat, (∀ i, 1≤i → i≤n → f i<c) →
  ∃ a b, 1≤a ∧ 1≤b ∧ a+b≤n ∧ f a=f b ∧ f a=f (a+b)

def colouring13 (i : Nat) : Nat :=
  if i=1 ∨ i=4 ∨ i=10 ∨ i=13 then 0
  else if i=2 ∨ i=3 ∨ i=11 ∨ i=12 then 1 else 2

theorem colouring13_range (i : Nat) : colouring13 i < 3 := by
  unfold colouring13
  split <;> try omega
  split <;> omega

theorem colouring13_finite :
    ∀ a b : Fin 14, 1≤a.val → 1≤b.val → a.val+b.val≤13 →
      ¬ (colouring13 a.val = colouring13 b.val ∧
         colouring13 a.val = colouring13 (a.val+b.val)) := by decide

theorem colouring13_no_mono (a b : Nat) (ha : 1≤a) (hb : 1≤b) (h : a+b≤13) :
    ¬ (colouring13 a=colouring13 b ∧ colouring13 a=colouring13 (a+b)) :=
  colouring13_finite ⟨a,by omega⟩ ⟨b,by omega⟩ ha hb h

theorem not_schur13 : ¬ Schur 13 3 := by
  intro h
  obtain ⟨a,b,ha,hb,hab,h1,h2⟩ := h colouring13 (fun i _ _ => colouring13_range i)
  exact colouring13_no_mono a b ha hb hab ⟨h1,h2⟩

def pos (c i t : Nat) : Nat := 2*((i-1)*c+t)
def neg (c i t : Nat) : Nat := pos c i t + 1
def colourAssign (f : Nat→Nat) (c v : Nat) : Bool := f (v/c+1) == v%c

theorem pos_true_iff {f : Nat→Nat} {c i t : Nat} (hc : 0<c) (hi : 1≤i) (ht : t<c) :
    MakesTrue (colourAssign f c) (pos c i t) ↔ f i=t := by
  have hdiv : ((i-1)*c+t)/c+1=i := by
    rw [Nat.add_comm ((i-1)*c) t, Nat.add_mul_div_right _ _ hc, Nat.div_eq_of_lt ht]
    omega
  have hmod : ((i-1)*c+t)%c=t := by
    rw [Nat.mul_add_mod_self_right, Nat.mod_eq_of_lt ht]
  unfold MakesTrue colourAssign pos
  have hd : 2*((i-1)*c+t)/2=(i-1)*c+t := by omega
  have hp : 2*((i-1)*c+t)%2=0 := by omega
  rw [hd,hdiv,hmod,hp]
  simp

theorem neg_true_iff {f : Nat→Nat} {c i t : Nat} (hc : 0<c) (hi : 1≤i) (ht : t<c) :
    MakesTrue (colourAssign f c) (neg c i t) ↔ f i≠t := by
  have hdiv : ((i-1)*c+t)/c+1=i := by
    rw [Nat.add_comm ((i-1)*c) t, Nat.add_mul_div_right _ _ hc, Nat.div_eq_of_lt ht]
    omega
  have hmod : ((i-1)*c+t)%c=t := by
    rw [Nat.mul_add_mod_self_right, Nat.mod_eq_of_lt ht]
  unfold MakesTrue colourAssign neg pos
  have hd : (2*((i-1)*c+t)+1)/2=(i-1)*c+t := by omega
  have hp : (2*((i-1)*c+t)+1)%2=1 := by omega
  rw [hd,hdiv,hmod,hp]
  simp

def pairs (c : Nat) : List (Nat×Nat) :=
  if c=2 then [(0,1)] else [(0,1),(0,2),(1,2)]

def atLeast (n c : Nat) : Formula :=
  (List.range' 1 n).map (fun i => (List.range c).map (pos c i))

def atMost (n c : Nat) : Formula :=
  (List.range' 1 n).flatMap (fun i => (pairs c).map (fun p => [neg c i p.1,neg c i p.2]))

def tripleClause (c a b t : Nat) : Clause :=
  if a=b then [neg c a t,neg c (a+b) t]
  else [neg c a t,neg c b t,neg c (a+b) t]

def triples (n c : Nat) : Formula :=
  (List.range' 1 n).flatMap (fun a => (List.range' a (n+1-2*a)).flatMap
    (fun b => (List.range c).map (tripleClause c a b)))

def originals (n c : Nat) : Formula := atLeast n c ++ atMost n c ++ triples n c

theorem pair_bounds {c : Nat} (hc : c=2 ∨ c=3) {p : Nat×Nat} (hp : p∈pairs c) :
    p.1<p.2 ∧ p.2<c := by
  rcases hc with rfl | rfl
  · simp [pairs] at hp
    subst p; decide
  · simp [pairs] at hp
    rcases hp with rfl | rfl | rfl <;> decide

theorem colour_model (n c : Nat) (hc : c=2 ∨ c=3) (f : Nat→Nat)
    (hbound : ∀ i, 1≤i → i≤n → f i<c)
    (hno : ¬ ∃ a b, 1≤a ∧ 1≤b ∧ a+b≤n ∧ f a=f b ∧ f a=f (a+b)) :
    Model (colourAssign f c) (originals n c) := by
  have hcp : 0<c := by omega
  intro cl hcl
  unfold originals at hcl
  rcases List.mem_append.mp hcl with hcl | hcl
  · rcases List.mem_append.mp hcl with hcl | hcl
    · obtain ⟨i,hi,he⟩ := List.mem_map.mp hcl
      subst cl
      have hi' := List.mem_range'_1.mp hi
      have ht := hbound i hi'.1 (by omega)
      exact ⟨pos c i (f i), List.mem_map_of_mem (List.mem_range.mpr ht),
         (pos_true_iff hcp hi'.1 ht).mpr rfl⟩
    · obtain ⟨i,hi,hp⟩ := List.mem_flatMap.mp hcl
      obtain ⟨p,hp',rfl⟩ := List.mem_map.mp hp
      have hi' := List.mem_range'_1.mp hi
      have ht := pair_bounds hc hp'
      by_cases he : f i=p.1
      · have hn : f i≠p.2 := by omega
        exact ⟨neg c i p.2,by simp,(neg_true_iff hcp hi'.1 ht.2).mpr hn⟩
      · exact ⟨neg c i p.1,by simp,(neg_true_iff hcp hi'.1 (by omega)).mpr he⟩
  · obtain ⟨a,ha,hb⟩ := List.mem_flatMap.mp hcl
    obtain ⟨b,hb0,ht⟩ := List.mem_flatMap.mp hb
    obtain ⟨t,ht0,rfl⟩ := List.mem_map.mp ht
    have ha' := List.mem_range'_1.mp ha
    have hb' := List.mem_range'_1.mp hb0
    have ht' := List.mem_range.mp ht0
    have hbpos : 1≤b := by omega
    have hsum : a+b≤n := by omega
    have hspos : 1≤a+b := by omega
    have hn : ¬ (f a=t ∧ f b=t ∧ f (a+b)=t) :=
      fun h => hno ⟨a,b,ha'.1,hbpos,hsum,h.1.trans h.2.1.symm,h.1.trans h.2.2.symm⟩
    by_cases h1 : f a=t
    · by_cases h2 : f b=t
      · have h3 : f (a+b)≠t := fun h3 => hn ⟨h1,h2,h3⟩
        refine ⟨neg c (a+b) t, ?_, (neg_true_iff hcp hspos ht').mpr h3⟩
        unfold tripleClause
        split <;> simp
      · have hab : a≠b := by intro e; subst b; contradiction
        exact ⟨neg c b t,by simp [tripleClause,hab],(neg_true_iff hcp hbpos ht').mpr h2⟩
    · refine ⟨neg c a t, ?_, (neg_true_iff hcp ha'.1 ht').mpr h1⟩
      unfold tripleClause
      split <;> simp

theorem schur_of_no_model (n c : Nat) (hc : c=2 ∨ c=3)
    (h : ¬ ∃ a : Assignment, Model a (originals n c)) : Schur n c := by
  intro f hf
  apply Classical.byContradiction
  intro hno
  exact h ⟨colourAssign f c, colour_model n c hc f hf hno⟩

#print axioms not_schur13
#print axioms colour_model
#print axioms schur_of_no_model
end Schur664
