import Join
import Turn
import Finish
open LoomE3 Shelf10 Pell495 Pell501 Turn506 Finish506 Join506
set_option maxRecDepth 100000
set_option maxHeartbeats 8000000
namespace JoinRows506

theorem checkedAt (d a0 i : Nat) (rs : List Pell501.Row) (hc : checkedRows d a0 (state d a0 i) rs)
    (j : Nat) (r : Pell501.Row) (hr : rs[j]? = some r) :
    rowOK d a0 (state d a0 (i+j)) r ∧
      (j+1<rs.length → 1<r.2.1) ∧ (j+1=rs.length → r=(a0,1,2*a0)) := by
  induction rs generalizing i j with
  | nil => exact False.elim hc
  | cons a rs ih =>
    cases rs with
    | nil =>
      change rowOK d a0 (state d a0 i) a ∧ a=(a0,1,2*a0) at hc
      cases j with
      | zero => simp at hr; subst r; exact ⟨by simpa using hc.1,by simp,fun _=>hc.2⟩
      | succ j => simp at hr
    | cons b bs =>
      change rowOK d a0 (state d a0 i) a ∧ 1<a.2.1 ∧ checkedRows d a0 (state d a0 (i+1)) (b::bs) at hc
      cases j with
      | zero =>
        simp at hr
        subst r
        refine ⟨by simpa using hc.1,fun _=>hc.2.1,?_⟩
        intro h
        simp at h
      | succ j =>
        have hae : i+(j+1)=i+1+j := by omega
        have hnext := ih (i:=i+1) hc.2.2 j (by simpa using hr)
        refine ⟨by simpa only [hae] using hnext.1,?_,?_⟩
        · intro hh; exact hnext.2.1 (by simp at hh ⊢; omega)
        · intro hh; exact hnext.2.2 (by simp at hh ⊢; omega)

theorem lag (d a0 j : Nat) :
    (state d a0 j).r=(before d a0 j).2.1 ∧
    (state d a0 j).s=(before d a0 j).2.2.2 := by
  cases j <;> simp [state,before,Pell495.start,next]

theorem mappedRow (rs : List Pell501.Row) (j : Nat) (hj : j<rs.length) :
    ∃ r, rs[j]?=some r ∧ (rs.map pv)[j]?=some (pv r) := by
  let r := rs[j]
  have hr : rs[j]?=some r := by simp [r,hj]
  exact ⟨r,hr,by simp [List.getElem?_map,hr]⟩

theorem interiorFromChecks (d a0 x y : Nat) (rs : List Pell501.Row)
    (h : floorBound d a0) (hc : checkedRows d a0 (Pell495.start a0) rs)
    (j : Nat) (hj : j+1<rs.length) :
    ∃ p, Passes shelf (env d a0 x y rs j) loopRoot (env d a0 x y rs (j+1)) loopRoot p := by
  obtain ⟨r,hr,hmap⟩ := mappedRow rs j (by omega)
  have hcheck := checkedAt d a0 0 rs hc j r hr
  have hok : rowOK d a0 (state d a0 j) r := by simpa using hcheck.1
  have hstep := rowMatches d a0 j r h hok
  rcases r with ⟨M,Z,A⟩
  obtain ⟨hM,hZ,hA,hrel,hnorm,hlow,hhigh⟩ := hok
  have hz1 := hcheck.2.1 hj
  have hM' : (state d a0 (j+1)).m=M := congrArg Prod.fst hstep
  have hZ' : (state d a0 (j+1)).z=Z := congrArg (fun a : Pell501.Row => a.2.1) hstep
  have hA' : (state d a0 (j+1)).a=A := congrArg (fun a : Pell501.Row => a.2.2) hstep
  generalize hb : before d a0 j = b
  rcases b with ⟨p2,p1,q2,q1⟩
  have hup := convergentUpdate d a0 j
  rw [hb] at hup
  simp only at hup
  have hlag := lag d a0 j
  rw [hb] at hlag
  simp only at hlag
  obtain ⟨p,ht⟩ := interior d a0 x y j (state d a0 j).m (state d a0 j).z (state d a0 j).a
      p2 p1 q2 q1 (j%2) M Z A (rs.map pv) hmap hZ hA hM hrel hnorm hlow hhigh
      (by simpa using hj) hz1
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

theorem lastFromChecks (d a0 x y : Nat) (rs : List Pell501.Row)
    (h : floorBound d a0) (hc : checkedRows d a0 (Pell495.start a0) rs)
    (j : Nat) (hj : j+1=rs.length) :
    ∃ p, Computes shelf (env d a0 x y rs j) loopRoot (positiveReturn d a0 x y rs) p := by
  obtain ⟨r,hr,hmap⟩ := mappedRow rs j (by omega)
  have hcheck := checkedAt d a0 0 rs hc j r hr
  have hok : rowOK d a0 (state d a0 j) r := by simpa using hcheck.1
  have hlast := hcheck.2.2 hj
  subst r
  obtain ⟨hM,hZ,hA,hrel,hnorm,hlow,hhigh⟩ := hok
  generalize hb : before d a0 j = b
  rcases b with ⟨p2,p1,q2,q1⟩
  have hup := convergentUpdate d a0 j
  rw [hb] at hup
  simp only at hup
  obtain ⟨p,ht⟩ := lastTransfer d a0 x y j (state d a0 j).m (state d a0 j).z (state d a0 j).a
      p2 p1 q2 q1 (j%2) a0 1 (2*a0) (rs.map pv) hmap hZ hA hM hrel hnorm hlow hhigh
      (by simpa using hj) rfl rfl (by omega)
  obtain ⟨q,hq⟩ := finishPositive x y ((state d a0 j).p) ((state d a0 j).q) (1-j%2) (by omega)
  rw [hup.1,hup.2] at ht
  have hr := ht.computes hq
  have hodd : 1-j%2=rs.length%2 := by omega
  have hj' : rs.length-1=j := by omega
  have he : Finish506.result x y (state d a0 j).p (state d a0 j).q (1-j%2) = positiveReturn d a0 x y rs := by
    simp only [Finish506.result,Finish506.answer,positiveReturn,Pell501.answer,hodd,hj',Nat.two_mul,Nat.add_mul,Prod.mk.injEq]
    by_cases hz : rs.length%2=0 <;> simp [hz,and_comm,eq_comm]
  rw [he] at hr
  refine ⟨p+q,?_⟩
  have hroot : loopRoot=Proof506.root loopDef := rfl
  rw [hroot]
  simpa only [env,hb,periodV,List.length_map] using hr

/-- Only the stated backward inversion remains. -/
theorem smallestFromObserved (d a0 x y : Nat) (rs : List Pell501.Row) (actualPrice : Pair)
    (observed : Returns shelf (inputV d a0 x y rs) (.case ⟨"pell",3⟩ 0 .empty) actualPrice)
    (inversion : Returns shelf (inputV d a0 x y rs) (.case ⟨"pell",3⟩ 0 .empty) actualPrice →
      floorBound d a0 ∧ checkedRows d a0 (Pell495.start a0) rs) :
    0<x ∧ 0<y ∧ x*x=d*y*y+1 ∧
      ∀ X Y : Nat, 0<Y → X*X=d*Y*Y+1 → y≤Y ∧ x≤X := by
  obtain ⟨h,hc⟩ := inversion observed
  exact smallestConditional d a0 x y rs actualPrice observed inversion
    (fun j hj => interiorFromChecks d a0 x y rs h hc j hj)
    (fun j hj => lastFromChecks d a0 x y rs h hc j hj)

#print axioms checkedAt
#print axioms interiorFromChecks
#print axioms lastFromChecks
#print axioms smallestFromObserved
end JoinRows506
