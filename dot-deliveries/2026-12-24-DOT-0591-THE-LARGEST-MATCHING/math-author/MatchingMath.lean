import Lean
/- Pure finite mathematics, no Loom dependency. Vertex IDs on opposite sides
   are different even when their written natural labels coincide. -/
namespace Matching15
abbrev Edge := Nat × Nat
abbrev Graph := List Edge
def Matching (es ms : List Edge) : Prop :=
  (∀ e ∈ ms, e ∈ es) ∧ (ms.map Prod.fst).Nodup ∧ (ms.map Prod.snd).Nodup
def Cover (es : Graph) (ls rs : List Nat) : Prop :=
  ∀ e ∈ es, e.1 ∈ ls ∨ e.2 ∈ rs
def GraphGood (l r : Nat) (es : Graph) : Prop :=
  es.Nodup ∧ ∀ e ∈ es, e.1 < l ∧ e.2 < r
def CoverGood (l r : Nat) (ls rs : List Nat) : Prop :=
  ls.Nodup ∧ rs.Nodup ∧ (∀ v ∈ ls, v < l) ∧ (∀ v ∈ rs, v < r)
def Maximum (es ms : Graph) : Prop :=
  Matching es ms ∧ ∀ other, Matching es other → other.length ≤ ms.length

def endpoint (ls : List Nat) (e : Edge) : Sum Nat Nat :=
  if e.1 ∈ ls then .inl e.1 else .inr e.2

def taggedCover (ls rs : List Nat) : List (Sum Nat Nat) :=
  ls.map Sum.inl ++ rs.map Sum.inr

theorem endpoint_nodup (ls : List Nat) (ms : List Edge)
    (hl : (ms.map Prod.fst).Nodup) (hr : (ms.map Prod.snd).Nodup) :
    (ms.map (endpoint ls)).Nodup := by
  induction ms with
  | nil=>simp
  | cons e ms ih=>
    simp only [List.map_cons,List.nodup_cons] at hl hr ⊢
    refine ⟨?_,ih hl.2 hr.2⟩
    intro hm
    obtain ⟨f,hf,heq⟩:=List.mem_map.1 hm
    unfold endpoint at heq
    split at heq <;> split at heq
    · injection heq with h
      exact hl.1 (List.mem_map.2 ⟨f,hf,h⟩)
    · cases heq
    · cases heq
    · injection heq with h
      exact hr.1 (List.mem_map.2 ⟨f,hf,h⟩)

theorem endpoint_mem {es ms : Graph} {ls rs : List Nat}
    (hm : Matching es ms) (hc : Cover es ls rs) :
    ms.map (endpoint ls) ⊆ taggedCover ls rs := by
  intro v hv
  obtain ⟨e,he,rfl⟩:=List.mem_map.1 hv
  unfold endpoint taggedCover
  rw [List.mem_append]
  by_cases hl:e.1 ∈ ls
  · rw [if_pos hl]
    exact .inl (List.mem_map.2 ⟨e.1,hl,rfl⟩)
  · rw [if_neg hl]
    have hr: e.2∈rs := (hc e (hm.1 e he)).resolve_left hl
    exact .inr (List.mem_map.2 ⟨e.2,hr,rfl⟩)

/-- Every finite matching is at most the total number of listed cover slots.
    Repetitions in a cover list can only loosen the upper bound. -/
theorem matching_le_cover {es ms : Graph} {ls rs : List Nat}
    (hm : Matching es ms) (hc : Cover es ls rs) : ms.length ≤ ls.length + rs.length := by
  have h:=List.Nodup.length_le_of_subset (endpoint_nodup ls ms hm.2.1 hm.2.2) (endpoint_mem hm hc)
  simpa [taggedCover] using h

/-- Equal cardinalities certify maximum matching, against every other matching. -/
theorem optimal {es ms : Graph} {ls rs : List Nat}
    (hm : Matching es ms) (hc : Cover es ls rs) (he : ms.length=ls.length+rs.length) :
    Maximum es ms := by
  exact ⟨hm,fun other ho=>by rw [he];exact matching_le_cover ho hc⟩

theorem matching_nodup {es ms : Graph} (hm : Matching es ms) : ms.Nodup := by
  rw [List.nodup_iff_pairwise_ne] at *
  have hp:=hm.2.1
  rw [List.nodup_iff_pairwise_ne,List.pairwise_map] at hp
  exact hp.imp fun h he=>h (congrArg Prod.fst he)

-- Tightness also rules out repeated cover labels, even if the checker does
-- not explicitly test that property. A duplicate can be removed without
-- changing membership and would strictly lower the cover upper bound.
theorem shorter_same_members {α : Type u} (xs : List α) (h : ¬xs.Nodup) :
    ∃ ys:List α,ys.length<xs.length ∧ ∀ a,a∈ys↔a∈xs := by
  classical
  induction xs with
  | nil=>simp at h
  | cons a xs ih=>
    rw [List.nodup_cons] at h
    by_cases ha:a∈xs
    · refine ⟨xs,by simp,fun b=>?_⟩
      simp only [List.mem_cons]
      exact ⟨Or.inr,fun hh=>hh.elim (fun he=>he ▸ ha) id⟩
    · have ht:¬xs.Nodup:=fun hn=>h ⟨ha,hn⟩
      obtain ⟨ys,hy,hmem⟩:=ih ht
      refine ⟨a::ys,by simpa using hy,fun b=>?_⟩
      simp only [List.mem_cons,hmem]

theorem tight_cover_nodup {es ms : Graph} {ls rs : List Nat}
    (hm:Matching es ms) (hc:Cover es ls rs) (he:ms.length=ls.length+rs.length) :
    ls.Nodup ∧ rs.Nodup := by
  classical
  constructor
  · by_cases hl:ls.Nodup
    · exact hl
    · obtain ⟨ls',hlen,hmem⟩:=shorter_same_members ls hl
      have hc':Cover es ls' rs:=fun e h=> (hc e h).imp (hmem e.1).2 id
      have h:=matching_le_cover hm hc'
      omega
  · by_cases hr:rs.Nodup
    · exact hr
    · obtain ⟨rs',hlen,hmem⟩:=shorter_same_members rs hr
      have hc':Cover es ls rs':=fun e h=> (hc e h).imp id (hmem e.2).2
      have h:=matching_le_cover hm hc'
      omega

theorem matching_in_range {es ms : Graph} {l r : Nat} (hg:GraphGood l r es) (hm:Matching es ms) :
    ∀ e∈ms,e.1<l ∧ e.2<r := fun e he=>hg.2 e (hm.1 e he)

/-- Isolated or out-of-range vertices cannot occur in a tight cover: remove
    a label that hits no edge to obtain a smaller cover, contradicting tightness. -/
theorem tight_left_used {es ms : Graph} {ls rs : List Nat} (hm:Matching es ms)
    (hc:Cover es ls rs) (he:ms.length=ls.length+rs.length) :
    ∀ i∈ls, ∃ e∈es,e.1=i := by
  intro i hi
  by_cases hu:∃ e∈es,e.1=i
  · exact hu
  · have hc':Cover es (ls.erase i) rs := by
      intro e h
      rcases hc e h with hl|hr
      · exact .inl ((List.mem_erase_of_ne (fun hneq=>hu ⟨e,h,hneq⟩)).2 hl)
      · exact .inr hr
    have hh:=matching_le_cover hm hc'
    have hlen:(ls.erase i).length=ls.length-1:=by simp [List.length_erase,hi]
    have hp:=List.length_pos_of_mem hi
    omega
theorem tight_right_used {es ms : Graph} {ls rs : List Nat} (hm:Matching es ms)
    (hc:Cover es ls rs) (he:ms.length=ls.length+rs.length) :
    ∀ i∈rs, ∃ e∈es,e.2=i := by
  intro i hi
  by_cases hu:∃ e∈es,e.2=i
  · exact hu
  · have hc':Cover es ls (rs.erase i) := by
      intro e h
      rcases hc e h with hl|hr
      · exact .inl hl
      · exact .inr ((List.mem_erase_of_ne (fun hneq=>hu ⟨e,h,hneq⟩)).2 hr)
    have hh:=matching_le_cover hm hc'
    have hlen:(rs.erase i).length=rs.length-1:=by simp [List.length_erase,hi]
    have hp:=List.length_pos_of_mem hi
    omega
theorem tight_cover_good {es ms : Graph} {ls rs : List Nat} {l r : Nat}
    (hg:GraphGood l r es) (hm:Matching es ms) (hc:Cover es ls rs) (he:ms.length=ls.length+rs.length) :
    CoverGood l r ls rs := by
  obtain ⟨hl,hr⟩:=tight_cover_nodup hm hc he
  refine ⟨hl,hr,?_,?_⟩
  · intro i hi;obtain ⟨e,he',rfl⟩:=tight_left_used hm hc he i hi;exact (hg.2 e he').1
  · intro i hi;obtain ⟨e,he',rfl⟩:=tight_right_used hm hc he i hi;exact (hg.2 e he').2

#print axioms matching_le_cover
#print axioms optimal
#print axioms matching_nodup
#print axioms tight_cover_nodup
#print axioms tight_cover_good
end Matching15
