import PlanarEdges
namespace LoomE3.ShelfPlanar
open LoomE3.Invert
set_option maxRecDepth 20000
set_option maxHeartbeats 10000000

theorem forestRowInv (e : Value) (n m : Nat) (p : Value)
    (h:Eval program [e,.nat n,.nat m] forestRowBody (.case truth 1 p)) :
    ∃ a b c : Nat, e=.tuple [.nat a,.nat b,.nat c] ∧ a<n ∧ b<n ∧ c≤m := by
  have hf := tagTrueNotFalse p
  have hn := tagTrueNotNone p
  obtain ⟨p0,h0,h⟩ := guardInv h hf hn
  obtain ⟨l,hl,hlit,rfl⟩ := eqCallInv h0
  have he := litInv hlit
  cases he
  obtain ⟨xs,hx,hlen⟩ := lengthNatural hl
  have hin := knownLoc hx rfl
  subst e
  rcases xs with _|⟨a,xs⟩
  · simp at hlen
  rcases xs with _|⟨b,xs⟩
  · simp at hlen
  rcases xs with _|⟨c,xs⟩
  · simp at hlen
  have hz:xs.length=0 := by change xs.length+1+1+1=3 at hlen; omega
  have hz := List.length_eq_zero_iff.mp hz
  subst xs
  obtain ⟨p1,h1,h⟩ := guardInv h hf hn
  obtain ⟨a0,n0,ha,hn0,hle,rfl⟩ := ltCallInv h1
  have hn0' := knownLoc hn0 rfl
  cases hn0'
  have ha' := knownGet ha rfl rfl
  subst a
  obtain ⟨p2,h2,h⟩ := guardInv h hf hn
  obtain ⟨b0,n1,hb,hn1,hlt,rfl⟩ := ltCallInv h2
  have hn1' := knownLoc hn1 rfl
  cases hn1'
  have hb' := knownGet hb rfl rfl
  subst b
  obtain ⟨p3,h3,h⟩ := guardInv h hf hn
  obtain ⟨c0,m0,hc,hm0,hcm,rfl⟩ := leCallInv h3
  have hm0' := knownLoc hm0 rfl
  cases hm0'
  have hc' := knownGet hc rfl rfl
  subst c
  exact ⟨a0,b0,c0,rfl,hle,hlt,hcm⟩

def ForestRows (A : List Value) (m i : Nat) : Prop :=
  ∀ j, i≤j → j<A.length → ∃ a b c : Nat,
    A[j]?=some (.tuple [.nat a,.nat b,.nat c]) ∧ a<A.length ∧ b<A.length ∧ c≤m

theorem forestRowsInv (A : List Value) (m i : Nat) (p : Value)
    (hi:i≤A.length) (h:Eval program [.tuple A,.nat A.length,.nat m,.nat i] forestRowsBody (.case truth 1 p)) :
    ForestRows A m i := by
  have aux : ∀ d i p, A.length-i=d → i≤A.length →
      Eval program [.tuple A,.nat A.length,.nat m,.nat i] forestRowsBody (.case truth 1 p) → ForestRows A m i := by
    intro d
    induction d with
    | zero =>
      intro i p he hi h j hj hj'
      omega
    | succ d ih =>
      intro i p hd hi h
      have hlt:i<A.length := by omega
      obtain ⟨x,y,e,hx,hy,harm,hbody⟩ := compareCaseInv h (tagTrueNotNone p)
      have hx' := knownLoc hx rfl
      have hy' := knownLoc hy rfl
      cases hx'; cases hy'
      simp [kOrder,hlt,findArm] at harm
      subst e
      obtain ⟨pg,hg,hr⟩ := guardInv hbody (tagTrueNotFalse p) (tagTrueNotNone p)
      obtain ⟨args,ha,ht⟩ := callInv hg
      have hs : ∃ w, A[i]?=some w := by
        have hw := List.getElem?_eq_getElem hlt
        exact ⟨_,hw⟩
      obtain ⟨w,hw⟩ := hs
      have he : args=[w,.nat A.length,.nat m] := by
        apply argsValues ha
        exact .cons (getLocLocVal rfl rfl hw) (.cons (.loc rfl) (.cons (.loc rfl) .nil))
      subst args
      have hev := plainInv (d:=forestRowDef) rfl rfl ht
      obtain ⟨a,b,c,rfl,ha,hb,hc⟩ := forestRowInv w A.length m pg hev
      obtain ⟨args,hargs,htransfer⟩ := callInv hr
      have he : args=[.tuple A,.nat A.length,.nat m,.nat (i+1)] := by
        apply argsValues hargs
        exact .cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (plusVal rfl) .nil)))
      subst args
      have hrec := plainInv (d:=forestRowsDef) rfl rfl htransfer
      have hnext := ih (i+1) p (by omega) (by omega) hrec
      intro j hj hj'
      by_cases he:j=i
      · subst j
        exact ⟨a,b,c,hw,ha,hb,hc⟩
      · exact hnext j (by omega) hj'
  exact aux _ i p rfl hi h
#print axioms forestRowInv
#print axioms forestRowsInv
end LoomE3.ShelfPlanar
