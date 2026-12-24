import MatchingMath
namespace MatchingPacked605
open Matching15

/-- A tight cover uses just one endpoint per matching edge and
    no other vertices, including either side of an unmatched vertex. -/
def TightLocal (ms : Graph) (ls rs : List Nat) : Prop :=
  (∀ e ∈ ms, ¬ (e.1 ∈ ls ∧ e.2 ∈ rs)) ∧
  (∀ v ∈ ls, ∃ e ∈ ms, e.1 = v) ∧
  (∀ v ∈ rs, ∃ e ∈ ms, e.2 = v)

theorem map_nodup_inj {α β : Type} {xs : List α} {f : α → β}
    (hn : (xs.map f).Nodup) {a b : α} (ha : a ∈ xs) (hb : b ∈ xs)
    (he : f a = f b) : a=b := by
  induction xs with
  | nil => simp at ha
  | cons x xs ih =>
      simp only [List.map_cons,List.nodup_cons] at hn
      simp only [List.mem_cons] at ha hb
      rcases ha with hax|ha <;> rcases hb with hbx|hb
      · exact hax.trans hbx.symm
      · subst a
        exact False.elim (hn.1 (List.mem_map.mpr ⟨b,hb,he.symm⟩))
      · subst b
        exact False.elim (hn.1 (List.mem_map.mpr ⟨a,ha,he⟩))
      · exact ih hn.2 ha hb

theorem reverse_subset_of_length {α : Type} [DecidableEq α]
    {xs ys : List α} (hn : xs.Nodup) (hsub : xs ⊆ ys)
    (he : xs.length=ys.length) : ys ⊆ xs := by
  intro a ha
  by_cases hx : a∈xs
  · exact hx
  · have hsub' : xs ⊆ ys.erase a := by
      intro b hb
      have hne : b≠a := fun e => hx (e ▸ hb)
      exact (List.mem_erase_of_ne hne).mpr (hsub hb)
    have hlen := List.Nodup.length_le_of_subset hn hsub'
    have hy : (ys.erase a).length=ys.length-1 := by simp [ha]
    have hpos := List.length_pos_of_mem ha
    omega

theorem tagged_nodup {ls rs : List Nat} (hl : ls.Nodup) (hr : rs.Nodup) :
    (taggedCover ls rs).Nodup := by
  unfold taggedCover
  rw [List.nodup_append]
  refine ⟨?_,?_,?_⟩
  · rw [List.nodup_iff_pairwise_ne,List.pairwise_map]
    rw [List.nodup_iff_pairwise_ne] at hl
    exact hl.imp fun h he=>h (Sum.inl.inj he)
  · rw [List.nodup_iff_pairwise_ne,List.pairwise_map]
    rw [List.nodup_iff_pairwise_ne] at hr
    exact hr.imp fun h he=>h (Sum.inr.inj he)
  · intro a ha b hb he
    obtain ⟨x,_,rfl⟩:=List.mem_map.mp ha
    obtain ⟨y,_,rfl⟩:=List.mem_map.mp hb
    cases he

theorem tight_sub {ms : Graph} {ls rs : List Nat} (h : TightLocal ms ls rs) :
    taggedCover ls rs ⊆ ms.map (endpoint ls) := by
  intro v hv
  rw [taggedCover,List.mem_append] at hv
  rcases hv with hv|hv
  · obtain ⟨a,ha,rfl⟩ := List.mem_map.mp hv
    obtain ⟨e,he,hev⟩ := h.2.1 a ha
    refine List.mem_map.mpr ⟨e,he,?_⟩
    simp [endpoint,hev,ha]
  · obtain ⟨a,ha,rfl⟩ := List.mem_map.mp hv
    obtain ⟨e,he,hev⟩ := h.2.2 a ha
    have hn : e.1∉ls := fun hl=>h.1 e he ⟨hl,hev ▸ ha⟩
    refine List.mem_map.mpr ⟨e,he,?_⟩
    simp [endpoint,hev,hn]

theorem local_from_sub {es ms : Graph} {ls rs : List Nat}
    (hm : Matching es ms) (h : taggedCover ls rs ⊆ ms.map (endpoint ls)) :
    TightLocal ms ls rs := by
  constructor
  · intro e he both
    have hv : Sum.inr e.2 ∈ taggedCover ls rs := by
      simp [taggedCover,both.2]
    obtain ⟨f,hf,heq⟩ := List.mem_map.mp (h hv)
    unfold endpoint at heq
    split at heq
    · cases heq
    · rename_i hn
      have hfe : f.2=e.2 := Sum.inr.inj heq
      have ef := map_nodup_inj hm.2.2 hf he hfe
      exact hn (ef ▸ both.1)
  · constructor
    · intro v hv
      have hv' : Sum.inl v ∈ taggedCover ls rs := by simp [taggedCover,hv]
      obtain ⟨e,he,heq⟩ := List.mem_map.mp (h hv')
      unfold endpoint at heq
      split at heq
      · exact ⟨e,he,Sum.inl.inj heq⟩
      · cases heq
    · intro v hv
      have hv' : Sum.inr v ∈ taggedCover ls rs := by simp [taggedCover,hv]
      obtain ⟨e,he,heq⟩ := List.mem_map.mp (h hv')
      unfold endpoint at heq
      split at heq
      · cases heq
      · exact ⟨e,he,Sum.inr.inj heq⟩

theorem tight_local_iff {es ms : Graph} {ls rs : List Nat}
    (hm : Matching es ms) (hc : Cover es ls rs)
    (hl : ls.Nodup) (hr : rs.Nodup) :
    TightLocal ms ls rs ↔ ms.length=ls.length+rs.length := by
  constructor
  · intro h
    have hlower := List.Nodup.length_le_of_subset (tagged_nodup hl hr) (tight_sub h)
    have hupper := matching_le_cover hm hc
    simp [taggedCover] at hlower
    omega
  · intro he
    have hsub : ms.map (endpoint ls) ⊆ taggedCover ls rs := endpoint_mem hm hc
    have hn := endpoint_nodup ls ms hm.2.1 hm.2.2
    have he' : (ms.map (endpoint ls)).length=(taggedCover ls rs).length := by
      simpa [taggedCover] using he
    exact local_from_sub hm (reverse_subset_of_length hn hsub he')

def rowAt (G : List Nat) (i : Nat) : Nat := G[i]?.getD 0
def mateAt (r : Nat) (M : List Nat) (i : Nat) : Nat := M[i]?.getD r
def maskList (n a : Nat) : List Nat := (List.range n).filter fun i => a.testBit i
def rowGraph (l r : Nat) (G : List Nat) : Graph :=
  (List.range l).flatMap fun i => (maskList r (rowAt G i)).map fun j => (i,j)
def activeLeft (l r : Nat) (M : List Nat) : List Nat :=
  (List.range l).filter fun i => decide (mateAt r M i < r)
def matchGraph (l r : Nat) (M : List Nat) : Graph :=
  (activeLeft l r M).map fun i => (i,mateAt r M i)

theorem mem_maskList (n a i : Nat) :
    i ∈ maskList n a ↔ i<n ∧ a.testBit i=true := by
  simp [maskList,List.mem_filter]

theorem maskList_nodup (n a : Nat) : (maskList n a).Nodup :=
  List.filter_sublist.nodup List.nodup_range

theorem mem_rowGraph (l r : Nat) (G : List Nat) (i j : Nat) :
    (i,j) ∈ rowGraph l r G ↔ i<l ∧ j<r ∧ (rowAt G i).testBit j=true := by
  constructor
  · intro h
    obtain ⟨x,hx,h⟩ := List.mem_flatMap.mp h
    obtain ⟨y,hy,he⟩ := List.mem_map.mp h
    cases he
    exact ⟨List.mem_range.mp hx,(mem_maskList _ _ _).mp hy⟩
  · rintro ⟨hi,hj,hbit⟩
    apply List.mem_flatMap.mpr
    exact ⟨i,List.mem_range.mpr hi,List.mem_map.mpr ⟨j,(mem_maskList _ _ _).mpr ⟨hj,hbit⟩,rfl⟩⟩

theorem mem_activeLeft (l r : Nat) (M : List Nat) (i : Nat) :
    i∈activeLeft l r M ↔ i<l ∧ mateAt r M i<r := by
  simp [activeLeft,List.mem_filter]

theorem activeLeft_nodup (l r : Nat) (M : List Nat) :
    (activeLeft l r M).Nodup := List.filter_sublist.nodup List.nodup_range

theorem mem_matchGraph (l r : Nat) (M : List Nat) (i j : Nat) :
    (i,j) ∈ matchGraph l r M ↔ i<l ∧ mateAt r M i<r ∧ j=mateAt r M i := by
  constructor
  · intro h
    obtain ⟨x,hx,he⟩:=List.mem_map.mp h
    cases he
    exact ⟨((mem_activeLeft _ _ _ _).mp hx).1,((mem_activeLeft _ _ _ _).mp hx).2,rfl⟩
  · rintro ⟨hi,hj,rfl⟩
    exact List.mem_map.mpr ⟨i,(mem_activeLeft _ _ _ _).mpr ⟨hi,hj⟩,rfl⟩

def ShapeGood (l r : Nat) (G M : List Nat) (A B : Nat) : Prop :=
  G.length=l ∧ M.length=l ∧ (∀ i, i<l → rowAt G i<2^r) ∧
  (∀ i, i<l → mateAt r M i≤r) ∧ A<2^l ∧ B<2^r

/-- In source traversal this is exactly no repeated non-sentinel right
    index, tested by the Used mask. -/
def RightUnique (l r : Nat) (M : List Nat) : Prop :=
  (activeLeft l r M |>.map (mateAt r M)).Nodup

def EdgesGood (l r : Nat) (G M : List Nat) : Prop :=
  ∀ i, i<l → mateAt r M i<r → (rowAt G i).testBit (mateAt r M i)=true

def CoveredRows (l r : Nat) (G : List Nat) (A B : Nat) : Prop :=
  ∀ i, i<l → A.testBit i=false →
    ∀ j, j<r → (rowAt G i).testBit j=true → B.testBit j=true

def LocalTight (l r : Nat) (M : List Nat) (A B : Nat) : Prop :=
  (∀ i, i<l → mateAt r M i<r →
    (A.testBit i=true ↔ B.testBit (mateAt r M i)=false)) ∧
  (∀ i, i<l → mateAt r M i=r → A.testBit i=false) ∧
  (∀ j, j<r → B.testBit j=true → ∃ i, i<l ∧ mateAt r M i=j)

def CanonicalGood (l r : Nat) (G M : List Nat) (A B : Nat) : Prop :=
  ShapeGood l r G M A B ∧ EdgesGood l r G M ∧ RightUnique l r M ∧
  CoveredRows l r G A B ∧ LocalTight l r M A B

def TightGood (l r : Nat) (G M : List Nat) (A B : Nat) : Prop :=
  ShapeGood l r G M A B ∧ Matching (rowGraph l r G) (matchGraph l r M) ∧
  Cover (rowGraph l r G) (maskList l A) (maskList r B) ∧
  (matchGraph l r M).length=(maskList l A).length+(maskList r B).length

theorem matching_iff (l r : Nat) (G M : List Nat) :
    Matching (rowGraph l r G) (matchGraph l r M) ↔
    EdgesGood l r G M ∧ RightUnique l r M := by
  have hfst : (matchGraph l r M |>.map Prod.fst).Nodup := by
    simpa [matchGraph,List.map_map,Function.comp_def] using activeLeft_nodup l r M
  have hsnd : (matchGraph l r M |>.map Prod.snd).Nodup ↔ RightUnique l r M := by
    simp [matchGraph,RightUnique,List.map_map,Function.comp_def]
  constructor
  · intro h
    refine ⟨?_,hsnd.mp h.2.2⟩
    intro i hi hj
    have hm : (i,mateAt r M i)∈matchGraph l r M :=
      (mem_matchGraph _ _ _ _ _).mpr ⟨hi,hj,rfl⟩
    exact ((mem_rowGraph _ _ _ _ _).mp (h.1 _ hm)).2.2
  · rintro ⟨h,hu⟩
    refine ⟨?_,hfst,hsnd.mpr hu⟩
    rintro ⟨i,j⟩ hm
    obtain ⟨hi,hj,he⟩ := (mem_matchGraph _ _ _ _ _).mp hm
    rw [he]
    exact (mem_rowGraph _ _ _ _ _).mpr ⟨hi,hj,h i hi hj⟩

theorem cover_iff (l r : Nat) (G : List Nat) (A B : Nat) :
    Cover (rowGraph l r G) (maskList l A) (maskList r B) ↔
      CoveredRows l r G A B := by
  constructor
  · intro h i hi ha j hj hb
    have hm : (i,j)∈rowGraph l r G := (mem_rowGraph _ _ _ _ _).mpr ⟨hi,hj,hb⟩
    rcases h _ hm with hl|hr
    · have := ((mem_maskList _ _ _).mp hl).2
      simp_all
    · exact ((mem_maskList _ _ _).mp hr).2
  · intro h
    rintro ⟨i,j⟩ hm
    obtain ⟨hi,hj,hb⟩:=(mem_rowGraph _ _ _ _ _).mp hm
    cases ha : A.testBit i
    · exact .inr ((mem_maskList _ _ _).mpr ⟨hj,h i hi ha j hj hb⟩)
    · exact .inl ((mem_maskList _ _ _).mpr ⟨hi,ha⟩)

theorem local_tight_iff (l r : Nat) (G M : List Nat) (A B : Nat)
    (hshape : ShapeGood l r G M A B) (hm : Matching (rowGraph l r G) (matchGraph l r M))
    (hc : Cover (rowGraph l r G) (maskList l A) (maskList r B)) :
    LocalTight l r M A B ↔ TightLocal (matchGraph l r M) (maskList l A) (maskList r B) := by
  constructor
  · intro hl
    refine ⟨?_,?_,?_⟩
    · rintro ⟨i,j⟩ hm' ⟨ha,hb⟩
      obtain ⟨hi,hj,he⟩:=(mem_matchGraph _ _ _ _ _).mp hm'
      have ha' := ((mem_maskList _ _ _).mp ha).2
      have hb' := ((mem_maskList _ _ _).mp hb).2
      rw [he] at hb'
      have hfalse := (hl.1 i hi hj).mp ha'
      simp_all
    · intro i hi
      obtain ⟨hir,ha⟩:=(mem_maskList _ _ _).mp hi
      have hmle := hshape.2.2.2.1 i hir
      have hmlt : mateAt r M i<r := by
        by_cases hlt : mateAt r M i<r
        · exact hlt
        · have he : mateAt r M i=r := by omega
          have hf := hl.2.1 i hir he
          simp_all
      exact ⟨(i,mateAt r M i),(mem_matchGraph _ _ _ _ _).mpr ⟨hir,hmlt,rfl⟩,rfl⟩
    · intro j hj
      obtain ⟨hjr,hb⟩:=(mem_maskList _ _ _).mp hj
      obtain ⟨i,hi,he⟩:=hl.2.2 j hjr hb
      exact ⟨(i,j),(mem_matchGraph _ _ _ _ _).mpr ⟨hi,by omega,he.symm⟩,rfl⟩
  · intro ht
    refine ⟨?_,?_,?_⟩
    · intro i hi hj
      have he : (i,mateAt r M i)∈matchGraph l r M :=
        (mem_matchGraph _ _ _ _ _).mpr ⟨hi,hj,rfl⟩
      have hcov := hc _ (hm.1 _ he)
      constructor
      · intro ha
        cases hb : B.testBit (mateAt r M i)
        · rfl
        · exact False.elim (ht.1 _ he ⟨(mem_maskList _ _ _).mpr ⟨hi,ha⟩,
            (mem_maskList _ _ _).mpr ⟨hj,hb⟩⟩)
      · intro hb
        rcases hcov with hleft|hright
        · exact ((mem_maskList _ _ _).mp hleft).2
        · have hright' := ((mem_maskList _ _ _).mp hright).2
          simp_all
    · intro i hi hm'
      cases ha : A.testBit i
      · rfl
      · obtain ⟨⟨u,v⟩,he,hui⟩:=ht.2.1 i ((mem_maskList _ _ _).mpr ⟨hi,ha⟩)
        change u=i at hui
        subst u
        have hlt := ((mem_matchGraph _ _ _ _ _).mp he).2.1
        omega
    · intro j hj hb
      obtain ⟨⟨u,v⟩,he,hvj⟩:=ht.2.2 j ((mem_maskList _ _ _).mpr ⟨hj,hb⟩)
      change v=j at hvj
      subst v
      obtain ⟨hi,_,hmj⟩:=(mem_matchGraph _ _ _ _ _).mp he
      exact ⟨u,hi,hmj.symm⟩

theorem canonical_iff_tight (l r : Nat) (G M : List Nat) (A B : Nat) :
    CanonicalGood l r G M A B ↔ TightGood l r G M A B := by
  unfold CanonicalGood TightGood
  constructor
  · rintro ⟨hs,he,hu,hc,hl⟩
    have hm := (matching_iff l r G M).mpr ⟨he,hu⟩
    have hc' := (cover_iff l r G A B).mpr hc
    have hlocal := (local_tight_iff l r G M A B hs hm hc').mp hl
    exact ⟨hs,hm,hc',(tight_local_iff hm hc' (maskList_nodup l A) (maskList_nodup r B)).mp hlocal⟩
  · rintro ⟨hs,hm,hc,he⟩
    obtain ⟨hed,hu⟩:=(matching_iff l r G M).mp hm
    have hlocal := (tight_local_iff hm hc (maskList_nodup l A) (maskList_nodup r B)).mpr he
    exact ⟨hs,hed,hu,(cover_iff l r G A B).mp hc,(local_tight_iff l r G M A B hs hm hc).mpr hlocal⟩

theorem canonical_maximum {l r : Nat} {G M : List Nat} {A B : Nat}
    (h : CanonicalGood l r G M A B) : Maximum (rowGraph l r G) (matchGraph l r M) := by
  have ht := (canonical_iff_tight l r G M A B).mp h
  exact Matching15.optimal ht.2.1 ht.2.2.1 ht.2.2.2

end MatchingPacked605
#print axioms MatchingPacked605.canonical_iff_tight
#print axioms MatchingPacked605.canonical_maximum
