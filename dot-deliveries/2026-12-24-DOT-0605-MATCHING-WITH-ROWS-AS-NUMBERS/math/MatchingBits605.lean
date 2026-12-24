import MatchingPacked605
namespace MatchingPacked605

theorem shift_zero_iff (a n : Nat) : a>>>n=0 ↔ a<2^n := by
  rw [Nat.shiftRight_eq_div_pow]
  exact Nat.div_eq_zero_iff_lt (Nat.two_pow_pos n)

def bit (a i : Nat) : Nat := (a>>>i)&&&1

theorem bit_value (a i : Nat) : bit a i = if a.testBit i then 1 else 0 := by
  unfold bit
  have ht : (a>>>i).testBit 0 = a.testBit i := by rw [Nat.testBit_shiftRight,Nat.add_zero]
  simp only [Nat.testBit_zero] at ht
  rw [Nat.and_one_is_mod]
  have hm := Nat.mod_lt (a>>>i) (by decide : 0<2)
  by_cases h : (a>>>i)%2=1
  · simp [h] at ht
    simp [ht,h]
  · have hz : (a>>>i)%2=0 := by omega
    simp [hz] at ht
    simp [ht,hz]

theorem bit_eq_one (a i : Nat) : bit a i=1 ↔ a.testBit i=true := by
  rw [bit_value]
  cases a.testBit i <;> simp

theorem bit_eq_zero (a i : Nat) : bit a i=0 ↔ a.testBit i=false := by
  rw [bit_value]
  cases a.testBit i <;> simp

theorem xor_bits_iff (a b i j : Nat) :
    (bit a i ^^^ bit b j)=1 ↔ (a.testBit i=true ↔ b.testBit j=false) := by
  rw [bit_value,bit_value]
  cases a.testBit i <;> cases b.testBit j <;> decide

theorem bit_subset_iff (a b : Nat) :
    a&&&b=a ↔ ∀ i, a.testBit i=true → b.testBit i=true := by
  constructor
  · intro h i hi
    have he := congrArg (fun z : Nat => z.testBit i) h
    simp [Nat.testBit_and,hi] at he
    exact he
  · intro h
    apply Nat.eq_of_testBit_eq
    intro i
    rw [Nat.testBit_and]
    cases hi : a.testBit i
    · rfl
    · rw [h i hi]
      rfl

theorem restricted_subset_iff {a b n : Nat} (ha : a<2^n) :
    a&&&b=a ↔ ∀ i, i<n → a.testBit i=true → b.testBit i=true := by
  rw [bit_subset_iff]
  constructor
  · intro h i _ hi
    exact h i hi
  · intro h i hi
    have hin : i<n := by
      by_cases hin:i<n
      · exact hin
      · have hb := Nat.testBit_lt_two_pow
          (Nat.lt_of_lt_of_le ha (Nat.pow_le_pow_right (by decide) (show n≤i by omega)))
        simp_all
    exact h i hin hi

/-- OR of one-hot labels; its bit membership is independent of order. -/
def usedMask : List Nat → Nat
  | [] => 0
  | x::xs => 2^x ||| usedMask xs

theorem used_bit (xs : List Nat) (j : Nat) :
    (usedMask xs).testBit j=true ↔ j∈xs := by
  induction xs with
  | nil => simp [usedMask]
  | cons a xs ih =>
      simp only [usedMask,Nat.testBit_or,Nat.testBit_two_pow,Bool.or_eq_true,
        decide_eq_true_eq,List.mem_cons,ih]
      rw [eq_comm]

theorem used_set (u j k : Nat) :
    (u ||| (1<<<j)).testBit k=true ↔ u.testBit k=true ∨ k=j := by
  rw [Nat.testBit_or,Nat.one_shiftLeft,Nat.testBit_two_pow]
  simp only [Bool.or_eq_true,decide_eq_true_eq]
  exact or_congr Iff.rfl eq_comm

def scanUsed : List Nat → Nat → Option Nat
  | [],u => some u
  | a::xs,u => if u.testBit a then none else scanUsed xs (u ||| (1<<<a))

def DisjointUsed (xs : List Nat) (u : Nat) : Prop :=
  ∀ j, j∈xs → u.testBit j=false

theorem scan_sound (xs : List Nat) (u v : Nat) (h : scanUsed xs u=some v) :
    xs.Nodup ∧ DisjointUsed xs u ∧
      ∀ j, v.testBit j=true ↔ u.testBit j=true ∨ j∈xs := by
  induction xs generalizing u v with
  | nil =>
      simp [scanUsed] at h
      subst v
      simp [DisjointUsed]
  | cons a xs ih =>
      cases hu : u.testBit a
      · simp only [scanUsed,hu,Bool.false_eq_true,ite_false] at h
        obtain ⟨hn,hd,hv⟩ := ih _ _ h
        have hna : a∉xs := by
          intro ha
          have hf := hd a ha
          have ht := (used_set u a a).mpr (Or.inr rfl)
          simp_all
        refine ⟨List.nodup_cons.mpr ⟨hna,hn⟩,?_,?_⟩
        · intro j hj
          simp only [List.mem_cons] at hj
          rcases hj with e|hj
          · rwa [e]
          · have hf := hd j hj
            cases hbit : u.testBit j
            · rfl
            · have ht := (used_set u a j).mpr (Or.inl hbit)
              simp_all
        · intro j
          rw [hv j,used_set]
          simp only [List.mem_cons]
          constructor
          · rintro ((h|h)|h)
            · exact .inl h
            · exact .inr (.inl h)
            · exact .inr (.inr h)
          · rintro (h|(h|h))
            · exact .inl (.inl h)
            · exact .inl (.inr h)
            · exact .inr h
      · simp [scanUsed,hu] at h

theorem scan_complete (xs : List Nat) (u : Nat)
    (hn : xs.Nodup) (hd : DisjointUsed xs u) : ∃ v, scanUsed xs u=some v := by
  induction xs generalizing u with
  | nil => exact ⟨u,rfl⟩
  | cons a xs ih =>
      have hna := (List.nodup_cons.mp hn).1
      have hnx := (List.nodup_cons.mp hn).2
      have ha := hd a (by simp)
      have hd' : DisjointUsed xs (u ||| (1<<<a)) := by
        intro j hj
        cases he : (u ||| (1<<<a)).testBit j
        · rfl
        · rcases (used_set u a j).mp he with hx|hx
          · have hf := hd j (by simp [hj])
            simp_all
          · subst j
            exact False.elim (hna hj)
      obtain ⟨v,hv⟩:=ih _ hnx hd'
      exact ⟨v,by simpa [scanUsed,ha] using hv⟩

theorem scan_iff_success (xs : List Nat) (u : Nat) :
    (∃ v, scanUsed xs u=some v) ↔ xs.Nodup ∧ DisjointUsed xs u := by
  constructor
  · rintro ⟨v,h⟩
    exact ⟨(scan_sound xs u v h).1,(scan_sound xs u v h).2.1⟩
  · rintro ⟨hn,hd⟩
    exact scan_complete xs u hn hd

theorem scan_zero_iff (xs : List Nat) :
    (∃ v, scanUsed xs 0=some v) ↔ xs.Nodup := by
  rw [scan_iff_success]
  simp [DisjointUsed]

theorem scan_zero_value (xs : List Nat) (v : Nat) (h : scanUsed xs 0=some v) :
    v=usedMask xs := by
  apply Nat.eq_of_testBit_eq
  intro j
  have h' := (scan_sound xs 0 v h).2.2 j
  rw [←used_bit xs j] at h'
  simp at h'
  cases e : v.testBit j <;> cases f : (usedMask xs).testBit j <;> simp_all

theorem used_mem_active (l r : Nat) (M : List Nat) (j : Nat) :
    j∈(activeLeft l r M).map (mateAt r M) ↔
      ∃ i, i<l ∧ mateAt r M i<r ∧ mateAt r M i=j := by
  constructor
  · intro h
    obtain ⟨i,hi,he⟩ := List.mem_map.mp h
    have hm := (mem_activeLeft _ _ _ _).mp hi
    exact ⟨i,hm.1,hm.2,he⟩
  · rintro ⟨i,hi,hm,he⟩
    exact List.mem_map.mpr ⟨i,(mem_activeLeft _ _ _ _).mpr ⟨hi,hm⟩,he⟩

def BitLocal (l r : Nat) (G M : List Nat) (A B : Nat) : Prop :=
  (∀ i, i<l → bit A i=0 → rowAt G i &&& B = rowAt G i) ∧
  (∀ i, i<l → mateAt r M i<r →
      bit (rowAt G i) (mateAt r M i)=1 ∧ (bit A i ^^^ bit B (mateAt r M i))=1) ∧
  (∀ i, i<l → mateAt r M i=r → bit A i=0) ∧
  (∃ u, scanUsed ((activeLeft l r M).map (mateAt r M)) 0 = some u ∧ B&&&u=B)

theorem bit_local_iff (l r : Nat) (G M : List Nat) (A B : Nat)
    (hs : ShapeGood l r G M A B) :
    BitLocal l r G M A B ↔ EdgesGood l r G M ∧ RightUnique l r M ∧
      CoveredRows l r G A B ∧ LocalTight l r M A B := by
  constructor
  · rintro ⟨hrow,hmatched,hnone,u,hscan,hB⟩
    have hu : RightUnique l r M := (scan_zero_iff _).mp ⟨u,hscan⟩
    refine ⟨?_,hu,?_,?_,?_,?_⟩
    · intro i hi hj
      exact (bit_eq_one _ _).mp (hmatched i hi hj).1
    · intro i hi ha j hj hbit
      exact (restricted_subset_iff (hs.2.2.1 i hi)).mp
        (hrow i hi ((bit_eq_zero _ _).mpr ha)) j hj hbit
    · intro i hi hj
      exact (xor_bits_iff _ _ _ _).mp (hmatched i hi hj).2
    · intro i hi hm
      exact (bit_eq_zero _ _).mp (hnone i hi hm)
    · intro j hj hbit
      have hmem := (bit_subset_iff _ _).mp hB j hbit
      rw [scan_zero_value _ _ hscan] at hmem
      obtain ⟨i,hi,_,he⟩ := (used_mem_active _ _ _ _).mp ((used_bit _ _).mp hmem)
      exact ⟨i,hi,he⟩
  · rintro ⟨he,hu,hrow,hl,hnone,hB⟩
    refine ⟨?_,?_,?_,?_⟩
    · intro i hi hbit
      exact (restricted_subset_iff (hs.2.2.1 i hi)).mpr (hrow i hi ((bit_eq_zero _ _).mp hbit))
    · intro i hi hj
      exact ⟨(bit_eq_one _ _).mpr (he i hi hj),(xor_bits_iff _ _ _ _).mpr (hl i hi hj)⟩
    · intro i hi hm
      exact (bit_eq_zero _ _).mpr (hnone i hi hm)
    · obtain ⟨u,hscan⟩ := (scan_zero_iff _).mpr hu
      refine ⟨u,hscan,?_⟩
      apply (restricted_subset_iff hs.2.2.2.2.2).mpr
      intro j hj hbit
      obtain ⟨i,hi,hei⟩ := hB j hj hbit
      rw [scan_zero_value _ _ hscan]
      exact (used_bit _ _).mpr ((used_mem_active _ _ _ _).mpr ⟨i,hi,by omega,hei⟩)

theorem bit_iff_canonical (l r : Nat) (G M : List Nat) (A B : Nat) :
    ShapeGood l r G M A B ∧ BitLocal l r G M A B ↔ CanonicalGood l r G M A B := by
  constructor
  · rintro ⟨hs,hb⟩
    exact ⟨hs,(bit_local_iff l r G M A B hs).mp hb⟩
  · rintro ⟨hs,hc⟩
    exact ⟨hs,(bit_local_iff l r G M A B hs).mpr hc⟩

end MatchingPacked605
#print axioms MatchingPacked605.bit_iff_canonical
