import InverseEntry
import Reject0
import Reject1
import Reject2
open LoomE3 Shelf10 Pell495 Pell501 JoinRows506 InverseEntry506 Entry506 Turn506 Reject511
set_option maxRecDepth 100000
set_option maxHeartbeats 8000000
namespace PellWhole511

/-- Indexed formulation of the exact checking obligation for an original row. -/
def goodRow (d a0 i n : Nat) (r : Pell501.Row) : Prop :=
  rowOK d a0 (state d a0 i) r ∧
  (i+1<n → 1<r.2.1) ∧ (i+1=n → r=(a0,1,2*a0))

def allRows (d a0 s : Nat) (rs : List Pell501.Row) : Prop :=
  ∀ j r, rs[j]?=some r → rowOK d a0 (state d a0 (s+j)) r ∧
     (j+1<rs.length → 1<r.2.1) ∧ (j+1=rs.length → r=(a0,1,2*a0))

/-- `checkedRows` is recovered from the exact indexed obligations; no unchecked row survives. -/
theorem checkedFromIndices (d a0 s : Nat) (rs : List Pell501.Row)
    (hn : 0<rs.length) (h : allRows d a0 s rs) : checkedRows d a0 (state d a0 s) rs := by
  induction rs generalizing s with
  | nil => simp at hn
  | cons r rs ih =>
    have hfirst := h 0 r rfl
    cases rs with
    | nil =>
      change rowOK d a0 (state d a0 s) r ∧ r=(a0,1,2*a0)
      exact ⟨by simpa using hfirst.1,hfirst.2.2 rfl⟩
    | cons v vs =>
      change rowOK d a0 (state d a0 s) r ∧ 1<r.2.1 ∧ checkedRows d a0 (state d a0 (s+1)) (v::vs)
      refine ⟨by simpa using hfirst.1,hfirst.2.1 (by simp),ih (s:=s+1) (by simp) ?_⟩
      intro j a ha
      have hh := h (j+1) a (by simpa using ha)
      have he : s+1+j=s+(j+1) := by omega
      exact ⟨by simpa only [he] using hh.1,fun hj=>hh.2.1 (by simp at hj ⊢; omega),fun hj=>hh.2.2 (by simp at hj ⊢; omega)⟩

/-- A valid nonfinal row suffices for one exact loop transfer; no premise about future rows. -/
theorem interiorFromRow (d a0 x y : Nat) (rs : List Pell501.Row) (h : floorBound d a0)
    (j : Nat) (hj : j+1<rs.length) (r : Pell501.Row) (hr : rs[j]?=some r)
    (hok : rowOK d a0 (state d a0 j) r) (hz1 : 1<r.2.1) :
    ∃ p, Passes shelf (env d a0 x y rs j) loopRoot (env d a0 x y rs (j+1)) loopRoot p := by
  have hmap : (rs.map pv)[j]?=some (pv r) := by simp [List.getElem?_map,hr]
  have hstep := rowMatches d a0 j r h hok
  rcases r with ⟨M,Z,A⟩
  obtain ⟨hM,hZ,hA,hrel,hnorm,hlow,hhigh⟩ := hok
  have hM' : (state d a0 (j+1)).m=M := congrArg Prod.fst hstep
  have hZ' : (state d a0 (j+1)).z=Z := congrArg (fun a : Pell501.Row => a.2.1) hstep
  have hA' : (state d a0 (j+1)).a=A := congrArg (fun a : Pell501.Row => a.2.2) hstep
  generalize hb : before d a0 j = b
  rcases b with ⟨p2,p1,q2,q1⟩
  have hup := convergentUpdate d a0 j
  rw [hb] at hup; simp only at hup
  have hlag := lag d a0 j
  rw [hb] at hlag; simp only at hlag
  obtain ⟨p,ht⟩ := interior d a0 x y j (state d a0 j).m (state d a0 j).z (state d a0 j).a
    p2 p1 q2 q1 (j%2) M Z A (rs.map pv) hmap hZ hA hM hrel hnorm hlow hhigh (by simpa using hj) hz1
  have hodd : 1-j%2=(j+1)%2 := by omega
  refine ⟨p,?_⟩
  simp only [env,hb,periodV,List.length_map] at ⊢
  change Passes shelf _ loopRoot
    ([.nat d,.nat a0,periodV rs,.nat rs.length,.nat (j+1),.nat (state d a0 (j+1)).m,
      .nat (state d a0 (j+1)).z,.nat (state d a0 (j+1)).a,
      .nat (state d a0 j).r,.nat (state d a0 j).p,.nat (state d a0 j).s,.nat (state d a0 j).q,
      .nat ((j+1)%2),.nat 0,.nat x,.nat y]) loopRoot p
  rw [hM',hZ',hA',hlag.1,hlag.2,←hup.1,←hup.2,←hodd]
  have hroot : loopRoot=Proof506.root loopDef := rfl
  rw [hroot]
  simpa only [periodV,List.length_map] using ht

/-- A bad row really computes the negative truth tag, not merely a paper predicate. -/
theorem rejectFromRow (d a0 x y : Nat) (rs : List Pell501.Row)
    (j : Nat) (hj : j<rs.length) (r : Pell501.Row) (hr : rs[j]?=some r)
    (bad : ¬goodRow d a0 j rs.length r) :
    ∃ p, Computes shelf (env d a0 x y rs j) loopRoot (.case truth 0 .empty) p := by
  have hmap : (rs.map pv)[j]?=some (pv r) := by simp [List.getElem?_map,hr]
  rcases r with ⟨M,Z,A⟩
  generalize hb : before d a0 j = b
  rcases b with ⟨p2,p1,q2,q1⟩
  have hj' : j<(rs.map pv).length := by simpa using hj
  have bad' : ¬ (M≤a0 ∧ 0<Z ∧ 0<A ∧ M+(state d a0 j).m=(state d a0 j).a*(state d a0 j).z ∧
    d=M*M+(state d a0 j).z*Z ∧ A*Z≤a0+M ∧ a0+M<(A+1)*Z ∧
    (j+1<(rs.map pv).length → 1<Z) ∧ (j+1=(rs.map pv).length → M=a0 ∧ Z=1 ∧ A=a0+a0)) := by
    intro hc
    apply bad
    simp only [goodRow,rowOK,List.length_map,Prod.mk.injEq] at *
    obtain ⟨h1,h2,h3,h4,h5,h6,h7,h8,h9⟩ := hc
    exact ⟨⟨h1,h2,h3,h4,h5,h6,h7⟩,h8,fun h=>by obtain ⟨ha,hz,haa⟩:=h9 h; exact ⟨ha,hz,by omega⟩⟩
  have hroot : loopRoot=Proof506.root loopDef := rfl
  rw [hroot]
  simp only [env,hb,periodV]
  rw [←List.length_map (f:=pv)]
  by_cases hm : M<a0
  · exact reject0 d a0 x y j (state d a0 j).m (state d a0 j).z (state d a0 j).a p2 p1 q2 q1 (j%2) M Z A (rs.map pv) hmap hj' hm bad'
  · by_cases heq : M=a0
    · exact reject1 d a0 x y j (state d a0 j).m (state d a0 j).z (state d a0 j).a p2 p1 q2 q1 (j%2) M Z A (rs.map pv) hmap hj' heq bad'
    · exact reject2 d a0 x y j (state d a0 j).m (state d a0 j).z (state d a0 j).a p2 p1 q2 q1 (j%2) M Z A (rs.map pv) hmap hj' (by omega) bad'

/-- Entry succeeds with exact price from the already-inverted floor and length tests. -/
theorem entryExact (d a0 x y : Nat) (rs : List Pell501.Row) (h : floorBound d a0) (ha0:0<a0) (hlen:0<rs.length) :
    ∃ p, Passes shelf [inputV d a0 x y rs] mainRoot (env d a0 x y rs 0) loopRoot p := by
  obtain ⟨p,hp⟩ := positiveEntry d x y a0 (rs.map pv) ha0 h.1 h.2 (by simpa using hlen)
  refine ⟨p,?_⟩
  have hm : mainRoot=Proof506.root mainDef := rfl
  have hl : loopRoot=Proof506.root loopDef := rfl
  rw [hm,hl]
  simpa [inputV,periodV,env,state,Pell495.start,before,List.length_map] using hp

/-- Every indexed row is valid: a first bad row would give a complete truth.0 run. -/
theorem rowInversion (d a0 x y : Nat) (rs : List Pell501.Row) (actualPrice : Pair)
    (observed : Returns shelf (inputV d a0 x y rs) (.case ⟨"pell",3⟩ 0 .empty) actualPrice) :
    checkedRows d a0 (Pell495.start a0) rs := by
  obtain ⟨hf,ha,hlen⟩ := positiveEntryNecessary d a0 x y rs actualPrice observed
  obtain ⟨pe,he⟩ := entryExact d a0 x y rs hf ha hlen
  have hprefix (n : Nat) : ∀ j, j<n → ∀ r, rs[j]?=some r → goodRow d a0 j rs.length r := by
    induction n with
    | zero => intro j hj; omega
    | succ n ih =>
      intro j hjn r hr
      by_cases hh : j<n
      · exact ih j hh r hr
      have heq : j=n := by omega
      subst n
      have hj : j<rs.length := by
        by_cases h : j<rs.length
        · exact h
        · have hn : rs[j]?=none := List.getElem?_eq_none (by omega); rw [hn] at hr; contradiction
      by_cases hg : goodRow d a0 j rs.length r
      · exact hg
      · obtain ⟨pr,hrj⟩ := rejectFromRow d a0 x y rs j hj r hr hg
        have ht (k : Nat) (hk : k<j) : ∃ p, Passes shelf (env d a0 x y rs k) loopRoot (env d a0 x y rs (k+1)) loopRoot p := by
          obtain ⟨rr,hrr,_⟩ := mappedRow rs k (by omega)
          obtain ⟨hok,hz,_⟩ := ih k hk rr hrr
          exact interiorFromRow d a0 x y rs hf k (by omega) rr hrr hok (hz (by omega))
        classical
        let costs : Nat→Pair := fun k=>if hk:k<j then Classical.choose (ht k hk) else ⟨0,0⟩
        have hturn (k : Nat) (hk:k<j) : Passes shelf (env d a0 x y rs k) loopRoot (env d a0 x y rs (k+1)) loopRoot (costs k) := by
          simp only [costs,dif_pos hk]; exact Classical.choose_spec (ht k hk)
        have hl := loop hturn hrj
        have hm := he.computes hl
        have hret := program_returns_whole (d:=mainDef) rfl rfl hm
        have hv := (Returns.unique hret observed).1
        exact False.elim (by simp [truth] at hv)
  have hgood (j : Nat) (r : Pell501.Row) (hr : rs[j]?=some r) : goodRow d a0 j rs.length r :=
    hprefix (j+1) j (by omega) r hr
  exact checkedFromIndices d a0 0 rs hlen (fun j r hr=>by simpa [goodRow] using hgood j r hr)

/-- Program 10: the actual positive-mode return proves both coordinates least. -/
theorem smallest (d a0 x y : Nat) (rs : List Pell501.Row) (actualPrice : Pair)
    (observed : Returns shelf (inputV d a0 x y rs) (.case ⟨"pell",3⟩ 0 .empty) actualPrice) :
    0<x ∧ 0<y ∧ x*x=d*y*y+1 ∧ ∀ X Y : Nat, 0<Y → X*X=d*Y*Y+1 → y≤Y ∧ x≤X :=
  smallestFromObservedRows d a0 x y rs actualPrice observed (rowInversion d a0 x y rs actualPrice)

#print axioms checkedFromIndices
#print axioms rowInversion
#print axioms smallest
end PellWhole511
