import MatchingBits605
namespace MatchingPacked605

def rowGuard (r : Nat) (G : List Nat) (A B i : Nat) : Bool :=
  decide (rowAt G i >>> r = 0) &&
    (decide (bit A i ≠ 0) || decide (rowAt G i &&& B = rowAt G i))

def matchGuard (r : Nat) (G M : List Nat) (A B i : Nat) : Bool :=
  if mateAt r M i<r then
    decide (bit (rowAt G i) (mateAt r M i)=1) &&
    decide ((bit A i ^^^ bit B (mateAt r M i))=1)
  else if mateAt r M i=r then decide (bit A i=0) else false

/-- Descending-loop guard on typed natural lists; equivalent to the
    source's short-circuit guard ordering, without meter observations. -/
def scan (r : Nat) (G M : List Nat) (A B : Nat) : Nat → Nat → Bool
  | 0,u => decide (B&&&u=B)
  | k+1,u =>
      if rowGuard r G A B k && matchGuard r G M A B k then
        if mateAt r M k<r then
          if bit u (mateAt r M k)=0 then
            scan r G M A B k (u ||| (1<<<mateAt r M k))
          else false
        else scan r G M A B k u
      else false

def rightSequence (r : Nat) (M : List Nat) : Nat → List Nat
  | 0 => []
  | k+1 =>
    if mateAt r M k<r then mateAt r M k::rightSequence r M k
    else rightSequence r M k

theorem rightSequence_reverse (l r : Nat) (M : List Nat) :
    rightSequence r M l = ((activeLeft l r M).map (mateAt r M)).reverse := by
  induction l with
  | zero => simp [rightSequence,activeLeft]
  | succ l ih =>
      rw [rightSequence,ih]
      unfold activeLeft
      rw [List.range_succ,List.filter_append,List.map_append,List.reverse_append]
      by_cases h:mateAt r M l<r
      · simp [h]
      · simp [h]

def AllLocal (r : Nat) (G M : List Nat) (A B k : Nat) : Prop :=
  ∀ i, i<k → rowGuard r G A B i=true ∧ matchGuard r G M A B i=true

theorem allLocal_succ (r : Nat) (G M : List Nat) (A B k : Nat) :
    AllLocal r G M A B (k+1) ↔
      (rowGuard r G A B k=true ∧ matchGuard r G M A B k=true) ∧ AllLocal r G M A B k := by
  constructor
  · intro h
    exact ⟨h k (by omega),fun i hi=>h i (by omega)⟩
  · rintro ⟨hk,h⟩ i hi
    by_cases e:i=k
    · simpa [e] using hk
    · exact h i (by omega)

theorem scan_spec (r : Nat) (G M : List Nat) (A B k u : Nat) :
    scan r G M A B k u=true ↔ AllLocal r G M A B k ∧
      ∃ v, scanUsed (rightSequence r M k) u=some v ∧ B&&&v=B := by
  induction k generalizing u with
  | zero => simp [scan,AllLocal,rightSequence,scanUsed]
  | succ k ih =>
      rw [allLocal_succ]
      by_cases hr:rowGuard r G A B k=true
      · by_cases hm:matchGuard r G M A B k=true
        · by_cases hlt:mateAt r M k<r
          · by_cases hu:bit u (mateAt r M k)=0
            · have hb := (bit_eq_zero _ _).mp hu
              simp [scan,rightSequence,scanUsed,hr,hm,hlt,hu,hb,ih]
            · have hb : u.testBit (mateAt r M k)=true := by
                cases he:u.testBit (mateAt r M k)
                · exact False.elim (hu ((bit_eq_zero _ _).mpr he))
                · rfl
              simp [scan,rightSequence,scanUsed,hr,hm,hlt,hu,hb]
          · simp [scan,rightSequence,hr,hm,hlt,ih]
        · have hmf : matchGuard r G M A B k=false := by cases h:matchGuard r G M A B k <;> simp_all
          simp [scan,hr,hm]
      · have hrf : rowGuard r G A B k=false := by cases h:rowGuard r G A B k <;> simp_all
        simp [scan,hr]

theorem rowGuard_iff (r : Nat) (G : List Nat) (A B i : Nat) :
    rowGuard r G A B i=true ↔ rowAt G i<2^r ∧
      (bit A i=0 → rowAt G i&&&B=rowAt G i) := by
  simp only [rowGuard,Bool.and_eq_true,Bool.or_eq_true,decide_eq_true_eq,shift_zero_iff]
  constructor
  · rintro ⟨h,(hn|he)⟩
    · exact ⟨h,fun h0 => False.elim (hn h0)⟩
    · exact ⟨h,fun _=>he⟩
  · rintro ⟨h,he⟩
    by_cases h0:bit A i=0
    · exact ⟨h,Or.inr (he h0)⟩
    · exact ⟨h,Or.inl h0⟩

theorem matchGuard_iff (r : Nat) (G M : List Nat) (A B i : Nat) :
    matchGuard r G M A B i=true ↔ mateAt r M i≤r ∧
      (mateAt r M i<r → bit (rowAt G i) (mateAt r M i)=1 ∧
        (bit A i ^^^ bit B (mateAt r M i))=1) ∧
      (mateAt r M i=r → bit A i=0) := by
  unfold matchGuard
  by_cases hlt:mateAt r M i<r
  · have hnr : mateAt r M i≠r := by omega
    have hle : mateAt r M i≤r := by omega
    simp [hlt,hnr,hle]
  · by_cases he:mateAt r M i=r
    · simp [he]
    · have hnl : ¬mateAt r M i≤r := by omega
      simp [hlt,he,hnl]

theorem allLocal_iff (l r : Nat) (G M : List Nat) (A B : Nat) :
    AllLocal r G M A B l ↔
      (∀ i, i<l → rowAt G i<2^r) ∧ (∀ i, i<l → mateAt r M i≤r) ∧
      (∀ i, i<l → bit A i=0 → rowAt G i&&&B=rowAt G i) ∧
      (∀ i, i<l → mateAt r M i<r → bit (rowAt G i) (mateAt r M i)=1 ∧
        (bit A i ^^^ bit B (mateAt r M i))=1) ∧
      (∀ i, i<l → mateAt r M i=r → bit A i=0) := by
  constructor
  · intro h
    exact ⟨fun i hi => ((rowGuard_iff _ _ _ _ _).mp (h i hi).1).1,
      fun i hi=>((matchGuard_iff _ _ _ _ _ _).mp (h i hi).2).1,
      fun i hi=>((rowGuard_iff _ _ _ _ _).mp (h i hi).1).2,
      fun i hi=>((matchGuard_iff _ _ _ _ _ _).mp (h i hi).2).2.1,
      fun i hi=>((matchGuard_iff _ _ _ _ _ _).mp (h i hi).2).2.2⟩
  · rintro ⟨hr,hm,hrc,hmc,hn⟩ i hi
    exact ⟨(rowGuard_iff _ _ _ _ _).mpr ⟨hr i hi,hrc i hi⟩,
      (matchGuard_iff _ _ _ _ _ _).mpr ⟨hm i hi,hmc i hi,hn i hi⟩⟩

theorem usedMask_reverse (xs : List Nat) : usedMask xs.reverse=usedMask xs := by
  apply Nat.eq_of_testBit_eq
  intro j
  have h : (usedMask xs.reverse).testBit j=true ↔ (usedMask xs).testBit j=true := by
    rw [used_bit,used_bit,List.mem_reverse]
  cases a:(usedMask xs.reverse).testBit j <;> cases b:(usedMask xs).testBit j <;> simp_all

theorem nodup_reverse_iff (xs : List Nat) : xs.reverse.Nodup ↔ xs.Nodup := by
  rw [List.nodup_iff_pairwise_ne,List.pairwise_reverse,List.nodup_iff_pairwise_ne]
  exact ⟨fun h=>h.imp (fun hne=>Ne.symm hne),fun h=>h.imp (fun hne=>Ne.symm hne)⟩

theorem scanUsed_reverse (xs : List Nat) (B : Nat) :
    (∃ v, scanUsed xs.reverse 0=some v ∧ B&&&v=B) ↔
    (∃ v, scanUsed xs 0=some v ∧ B&&&v=B) := by
  constructor
  · rintro ⟨v,hv,hB⟩
    have hn := (scan_zero_iff _).mp ⟨v,hv⟩
    have hn' : xs.Nodup := (nodup_reverse_iff xs).mp hn
    obtain ⟨u,hu⟩ := (scan_zero_iff _).mpr hn'
    have hv' := scan_zero_value _ _ hv
    have hu' := scan_zero_value _ _ hu
    rw [usedMask_reverse] at hv'
    exact ⟨u,hu,by simpa [hu',←hv'] using hB⟩
  · rintro ⟨v,hv,hB⟩
    have hn := (scan_zero_iff _).mp ⟨v,hv⟩
    have hn' : xs.reverse.Nodup := (nodup_reverse_iff xs).mpr hn
    obtain ⟨u,hu⟩ := (scan_zero_iff _).mpr hn'
    have hv' := scan_zero_value _ _ hv
    have hu' := scan_zero_value _ _ hu
    rw [usedMask_reverse] at hu'
    exact ⟨u,hu,by simpa [hu',←hv'] using hB⟩

theorem scan_initial_iff (l r : Nat) (G M : List Nat) (A B : Nat)
    (hG : G.length=l) (hM : M.length=l) (hA : A<2^l) (hB : B<2^r) :
    scan r G M A B l 0=true ↔ CanonicalGood l r G M A B := by
  rw [scan_spec,rightSequence_reverse,scanUsed_reverse,allLocal_iff,←bit_iff_canonical]
  unfold ShapeGood BitLocal
  constructor
  · rintro ⟨⟨hr,hm,hrow,hmatch,hnone⟩,hscan⟩
    exact ⟨⟨hG,hM,hr,hm,hA,hB⟩,hrow,hmatch,hnone,hscan⟩
  · rintro ⟨⟨_,_,hr,hm,_,_⟩,hrow,hmatch,hnone,hscan⟩
    exact ⟨⟨hr,hm,hrow,hmatch,hnone⟩,hscan⟩

theorem scan_tight_iff (l r : Nat) (G M : List Nat) (A B : Nat)
    (hG : G.length=l) (hM : M.length=l) (hA : A<2^l) (hB : B<2^r) :
    scan r G M A B l 0=true ↔ TightGood l r G M A B :=
  (scan_initial_iff l r G M A B hG hM hA hB).trans (canonical_iff_tight l r G M A B)

end MatchingPacked605
#print axioms MatchingPacked605.scan_tight_iff
