import PlanarPlan
namespace LoomE3.ShelfPlanar
open LoomE3.Invert
set_option maxRecDepth 20000
set_option maxHeartbeats 10000000

theorem tagTrueNotFalse (p : Value) : Value.case truth 1 p≠tv false := by simp [tv]
theorem tagTrueNotNone (p : Value) : Value.case truth 1 p≠Value.none := by simp [truth,Value.none,option]

theorem edgeValidInv (e : Value) (n : Nat) (p : Value)
    (h:Eval program [e,.nat n] edgeValidBody (.case truth 1 p)) :
    ∃ a b : Nat, e=.tuple [.nat a,.nat b] ∧ a<n ∧ b<n := by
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
  have hz:xs.length=0 := by change xs.length+1+1=2 at hlen; omega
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
  exact ⟨a0,b0,rfl,hle,hlt⟩

theorem getLocLocVal {P : Program} {env : List Value} {s st si : Site} {j k i : Nat} {xs : List Value} {w : Value}
    (hj : env[j]?=some (.tuple xs)) (hk : env[k]?=some (.nat i)) (hi:xs[i]?=some w) :
    Eval P env (.get s (.loc st j) (.loc si k)) w := by
  have h : (getEvent (.tuple xs) (.nat i)).2=w := by simp [getEvent,hi]
  have h' : Val P (.obtain env s .get [] [.loc st j,.loc si k]) (getEvent (.tuple xs) (.nat i)).2 :=
    .obtainCons (.loc hj) (.obtainCons (.loc hk) (.obtainNil rfl .ret))
  exact h ▸ Val.get h'

def EdgeRows (G : List Value) (n i : Nat) : Prop :=
  ∀ j, i≤j → j<G.length → ∃ a b : Nat, G[j]?=some (.tuple [.nat a,.nat b]) ∧ a<n ∧ b<n

theorem edgesValidInv (G : List Value) (n i : Nat) (p : Value)
    (hi:i≤G.length) (h:Eval program [.tuple G,.nat n,.nat G.length,.nat i] edgesValidBody (.case truth 1 p)) :
    EdgeRows G n i := by
  have aux : ∀ d i p, G.length-i=d → i≤G.length →
      Eval program [.tuple G,.nat n,.nat G.length,.nat i] edgesValidBody (.case truth 1 p) → EdgeRows G n i := by
    intro d
    induction d with
    | zero =>
      intro i p he hi h j hj hj'
      omega
    | succ d ih =>
      intro i p hd hi h
      have hlt:i<G.length := by omega
      obtain ⟨x,y,e,hx,hy,harm,hbody⟩ := compareCaseInv h (tagTrueNotNone p)
      have hx' := knownLoc hx rfl
      have hy' := knownLoc hy rfl
      cases hx'; cases hy'
      simp [kOrder,hlt,findArm] at harm
      subst e
      obtain ⟨pg,hg,hr⟩ := guardInv hbody (tagTrueNotFalse p) (tagTrueNotNone p)
      obtain ⟨args,ha,ht⟩ := callInv hg
      have hs : ∃ w, G[i]?=some w := by
        have hw := List.getElem?_eq_getElem hlt
        exact ⟨_,hw⟩
      obtain ⟨w,hw⟩ := hs
      have he : args=[w,.nat n] := by
        apply argsValues ha
        exact .cons (getLocLocVal rfl rfl hw) (.cons (.loc rfl) .nil)
      subst args
      have hev := plainInv (d:=edgeValidDef) rfl rfl ht
      obtain ⟨a,b,rfl,ha,hb⟩ := edgeValidInv w n pg hev
      obtain ⟨args,hargs,htransfer⟩ := callInv hr
      have he : args=[.tuple G,.nat n,.nat G.length,.nat (i+1)] := by
        apply argsValues hargs
        exact .cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (plusVal rfl) .nil)))
      subst args
      have hrec := plainInv (d:=edgesValidDef) rfl rfl htransfer
      have hnext := ih (i+1) p (by omega) (by omega) hrec
      intro j hj hj'
      by_cases he:j=i
      · subst j
        exact ⟨a,b,hw,ha,hb⟩
      · exact hnext j (by omega) hj'
  exact aux _ i p rfl hi h
#print axioms edgeValidInv
#print axioms edgesValidInv
end LoomE3.ShelfPlanar
