import Shelf.Poly.ListChecks
namespace LoomE3.Poly12
open Generated
set_option linter.unusedSimpArgs false
set_option maxHeartbeats 8000000

def fl (fs : List (List Nat)) : Value := vl (fs.map nl)
def degree (f : List Nat) : Nat := f.length-1

def allowDegree : List (List Nat) → Nat → Bool
  | [],k => k==0
  | f::fs,k => if k=0 then true else allowDegree fs k || (degree f ≤ k && allowDegree fs (k-degree f))

theorem nl_vl (f : List Nat) : nl f=vl (f.map Value.nat) := by
  induction f with
  | nil => rfl
  | cons a as ih => simp [nl,vl,ih]

theorem nl_len (f : List Nat) : program.value 13 [nl f] = some (.nat f.length) := by rw [nl_vl]; simpa using lenVal (f.map Value.nat)

def natBool (b : Bool) : Value := .nat (if b then 1 else 0)

theorem subsetVal (fs : List (List Nat)) (k : Nat) :
    program.value 45 [fl fs,.nat k] = some (natBool (allowDegree fs k)) := by
  induction fs generalizing k with
  | nil =>
    rw [f_subset_value,body_f_subset];read
    simp [fl,vl,Value.empty,lengthEvent,qNE00,cmp_nat,allowDegree,natBool]
    by_cases h:k=0 <;> simp [h]
  | cons f fs ih =>
    rw [f_subset_value,body_f_subset];read
    simp only [fl,List.map_cons,vl,lengthEvent,List.length_cons,List.length_nil,Nat.reduceAdd,qNE20,Option.bind_some,cmp_nat,getEvent,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.getD_some,nl_len,sub_nat]
    have ht (j : Nat) : program.value 45 [vl (List.map nl fs),.nat j] = some (natBool (allowDegree fs j)) := ih j
    simp only [ht,Option.bind_some,natBool,cmp_nat]
    by_cases hk:k=0
    · simp [hk,allowDegree,natBool]
    · have h0 : ¬ k < 0 := by omega
      simp [hk,h0,allowDegree,natBool,degree]
      cases h1 : allowDegree fs k <;> cases h2 : allowDegree fs (k-(f.length-1)) <;>
        by_cases h3 : f.length-1≤k <;> simp_all <;> try omega
      all_goals have hn : ¬ f.length-1 < k := by omega
                have he : f.length-1 ≠ k := by omega
                have hl : ¬ f.length ≤ k+1 := by omega
                simp [hn,he,hl]

/-- A row stores a prime and its list of factors. The degree test ignores the prime value. -/
def rl (rows : List (Nat × List (List Nat))) : Value :=
  vl (rows.map fun r => .tuple [.nat r.1,fl r.2])
def allDegree (rows : List (Nat × List (List Nat))) (k : Nat) : Bool :=
  rows.all fun r=>allowDegree r.2 k

theorem allVal (rows : List (Nat × List (List Nat))) (k : Nat) :
    program.value 46 [rl rows,.nat k] = some (natBool (allDegree rows k)) := by
  induction rows with
  | nil =>
    rw [f_allallow_value,body_f_allallow];read
    simp [rl,vl,Value.empty,lengthEvent,qNE00,cmp_nat,allDegree,natBool]
  | cons r rs ih =>
    obtain ⟨p,fs⟩ := r
    rw [f_allallow_value,body_f_allallow];read
    simp only [rl,List.map_cons,vl,lengthEvent,List.length_cons,List.length_nil,Nat.reduceAdd,qNE20,Option.bind_some,cmp_nat,getEvent,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.getD_some,subsetVal]
    have ht : program.value 46 [vl (List.map (fun r => .tuple [.nat r.1,fl r.2]) rs),.nat k] = some (natBool (allDegree rs k)) := ih
    simp only [ht,natBool,Option.bind_some,cmp_nat]
    cases h : allowDegree fs k
    · have hh : allDegree ((p,fs)::rs) k = false := by simp [allDegree,h]
      rw [hh]; simp [h]
    · have hh : allDegree ((p,fs)::rs) k = allDegree rs k := by simp [allDegree,h]
      rw [hh]; simp [h]

/-- The subset recursion really selects positions, not a set of distinct factor values. -/
inductive Subsum : List (List Nat) → Nat → Prop where
  | nil : Subsum [] 0
  | skip {f fs k} : Subsum fs k → Subsum (f::fs) k
  | take {f fs k} : Subsum fs k → Subsum (f::fs) (degree f+k)

theorem subsum_zero (fs : List (List Nat)) : Subsum fs 0 := by induction fs with | nil=>exact .nil | cons f fs ih=>exact .skip ih

theorem allow_iff (fs : List (List Nat)) (k : Nat) :
    allowDegree fs k=true ↔ Subsum fs k := by
  induction fs generalizing k with
  | nil =>
    simp [allowDegree]; exact ⟨fun h=>h ▸ .nil,fun h=>by cases h;rfl⟩
  | cons f fs ih =>
    by_cases hk:k=0
    · subst k; simp [allowDegree,subsum_zero]
    · simp [allowDegree,hk,ih]
      constructor
      · rintro (h|⟨hle,h⟩)
        · exact .skip h
        · have hv : degree f+(k-degree f)=k := by omega
          exact hv ▸ Subsum.take h
      · intro h
        cases h with
        | skip h => exact .inl h
        | @take _ _ j h => exact .inr ⟨by omega,by simpa using h⟩

end LoomE3.Poly12
