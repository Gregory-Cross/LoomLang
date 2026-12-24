import PlanarEdgeDarts
namespace LoomE3.ShelfPlanar
open LoomE3.Invert
set_option maxRecDepth 20000
set_option maxHeartbeats 20000000

theorem eqCallFalseInv {env : List Value} {s : Site} {l r : Expr} {p : Value}
    (h : Eval program env (.call s 9 [l,r]) (.case truth 0 p)) :
    ∃ x y, Eval program env l (.nat x) ∧ Eval program env r (.nat y) ∧ x≠y ∧ p=.empty := by
  obtain ⟨args,ha,ht⟩ := callInv h
  obtain ⟨a,b,rfl,hl0,hr0⟩ := argsTwo ha
  have he := plainInv (d:=eqDef) rfl rfl ht
  have hn : Value.case truth 0 p≠Value.none := by simp [truth,Value.none,option]
  obtain ⟨x,y,e,hx,hy,harm,hbody⟩ := compareCaseInv he hn
  have hx' := knownLoc hx rfl
  have hy' := knownLoc hy rfl
  subst a; subst b
  by_cases hlt:x<y
  · simp [kOrder,hlt,findArm] at harm
    subst e
    have hh := litInv hbody
    cases hh
    exact ⟨x,y,hl0,hr0,by omega,rfl⟩
  · by_cases hne:x=y
    · simp [kOrder,hlt,hne,findArm] at harm
      subst e
      have hh := litInv hbody
      cases hh
    · simp [kOrder,hlt,hne,findArm] at harm
      subst e
      have hh := litInv hbody
      cases hh
      exact ⟨x,y,hl0,hr0,hne,rfl⟩

def nextIndexSpec (i n : Nat) : Nat := if i+1=n then 0 else i+1

theorem nextIndexInv (i n k : Nat)
    (h:Eval program [.nat i,.nat n] nextIndexBody (.nat k)) : k=nextIndexSpec i n := by
  have hn : (Value.nat k)≠Value.none := by simp [Value.none]
  obtain ⟨j,payload,body,hcmp,harm,hbody⟩ := choiceInv h hn
  cases j with
  | zero =>
    simp [findArm] at harm
    subst body
    obtain ⟨x,y,hx,hy,hne,rfl⟩ := eqCallFalseInv hcmp
    have h1 := valUnique hx (plusVal rfl)
    have h2 := knownLoc hy rfl
    cases h1; cases h2
    have h3 := valUnique hbody (plusVal rfl)
    have h4 := Value.nat.inj h3
    simp [nextIndexSpec,hne,h4]
  | succ j =>
    cases j with
    | zero =>
      simp [findArm] at harm
      subst body
      obtain ⟨x,hx,hy,rfl⟩ := eqCallInv hcmp
      have h1 := valUnique hx (plusVal rfl)
      have h2 := knownLoc hy rfl
      have he : i+1=n := (Value.nat.inj h1).symm.trans (Value.nat.inj h2)
      have h3 := litInv hbody
      cases h3
      simp [nextIndexSpec,he]
    | succ j => simp [findArm] at harm

#print axioms eqCallFalseInv
#print axioms nextIndexInv
end LoomE3.ShelfPlanar
