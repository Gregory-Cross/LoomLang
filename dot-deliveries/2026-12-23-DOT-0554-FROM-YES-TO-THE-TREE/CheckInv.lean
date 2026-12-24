import Shape
import CheckSafe
namespace LoomE3.ShelfPrime
open LoomE3.Invert

theorem yesNotFalse : yes≠tv false := by simp [yes,tv,truth]
theorem yesNotNone : yes≠Value.none := by simp [yes,Value.none,option]
theorem truthTagNotFalse (p : Value) : Value.case truth 1 p≠tv false := by simp [tv]
theorem truthTagNotNone (p : Value) : Value.case truth 1 p≠Value.none := by simp [Value.none,truth,option]

theorem checkInv (input : Value) (h : Eval program [input] checkBody yes) :
    ∃ n cert payload, input=question n cert ∧
      Eval program [.nat n,cert] primeBody (.case truth 1 payload) := by
  have hf := yesNotFalse
  have hn := yesNotNone
  obtain ⟨l,c,hl,hc,hflag,h⟩ := cmpGuardInv (b0:=false) (b1:=true) (b2:=false) h hf hn
  obtain ⟨xs,hx,hlen⟩ := lengthNatural hl
  have hi := knownLoc hx rfl
  have he := litInv hc
  simp at he
  subst c
  have hlen2 : xs.length=2 := by
    have h : l=2 := by
      by_cases hlt:l<2
      · simp [hlt] at hflag
      · apply Classical.byContradiction; intro hne
        simp [hlt,hne] at hflag
    omega
  subst input
  rcases xs with _ | ⟨nv,xs⟩
  · simp at hlen2
  rcases xs with _ | ⟨claim,xs⟩
  · simp at hlen2
  have hz : xs.length=0 := by change xs.length+1+1=2 at hlen2; omega
  have hz := List.length_eq_zero_iff.mp hz
  subst xs
  obtain ⟨n0,hget,h⟩ := letInv h
  have hn0 := knownGet hget rfl rfl
  subst n0
  obtain ⟨c0,hget,h⟩ := letInv h
  have hc0 := knownGet hget rfl rfl
  subst c0
  obtain ⟨n,z,hnv,hz,hflag,h⟩ := cmpGuardInv (b0:=false) (b1:=true) (b2:=true) h hf hn
  have hnv' := knownLoc hnv rfl
  subst nv
  obtain ⟨j,payload,body,hcl,harm,hbody⟩ := choiceInv h hn
  have hclaim := knownLoc hcl rfl
  subst claim
  cases j with
  | zero =>
    simp [findArm] at harm
    subst body
    obtain ⟨p,hcall,hret⟩ := guardInv hbody hf hn
    obtain ⟨args,ha,htransfer⟩ := callInv hcall
    have hargs : Args program [payload,.empty,.case ⟨"claim",3⟩ 0 payload,.nat n,.empty,question n payload] [.loc ⟨"check","s31"⟩ 3,.loc ⟨"check","s32"⟩ 0] [.nat n,payload] := .cons (.loc rfl) (.cons (.loc rfl) .nil)
    have he := argsValues ha hargs
    subst args
    have hc := plainInv (d:=primeDef) rfl rfl htransfer
    exact ⟨n,payload,p,rfl,hc⟩
  | succ j =>
    cases j with
    | zero =>
      simp [findArm] at harm
      subst body
      exact False.elim (avoids safe_s35 hbody)
    | succ j =>
      cases j with
      | zero =>
        simp [findArm] at harm
        subst body
        exact False.elim (avoids safe_s128 hbody)
      | succ j => simp [findArm] at harm

theorem wholeCheckInv {v : Value} {σ : Schedule} {k : Pair} {o : Outcome}
    (hr : Runs program σ v k o) (hy:o.result=.returned yes) :
    ∃ n c p, v=question n c ∧ Eval program [.nat n,c] primeBody (.case truth 1 p) := by
  have h := runsVal hr hy
  cases h with
  | enter h =>
    exact checkInv v (plainInv (d:=checkDef) rfl rfl h)
#print axioms checkInv
#print axioms wholeCheckInv
end LoomE3.ShelfPrime
