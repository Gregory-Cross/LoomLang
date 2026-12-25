import QuadRaw678
import Init.Data.Nat.Sqrt.Lemmas
namespace LoomE4.Poly678
set_option maxRecDepth 100000
set_option maxHeartbeats 10000000
set_option linter.unusedSimpArgs false
theorem goodReturns (a b c d r : Nat) (hg : good a b c d r) :
    ∃ p, Returns program (.tuple [.nat a,.nat b,.nat c,.nat d,.nat r]) (.nat 1) p := by
  have hc : program.value 1 [.nat a,.nat b,.nat c,.nat d,.nat r]=some (.nat 1) := by
    rw [value_plain (d:=checkDef) rfl rfl]
    simp [checkBody,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,calcEquation,hg]
  have hm : program.value program.entry [.tuple [.nat a,.nat b,.nat c,.nat d,.nat r]] = some (.nat 1) := by
    change program.value 2 [.tuple [.nat a,.nat b,.nat c,.nat d,.nat r]]=some (.nat 1)
    rw [value_plain (d:=mainDef) rfl rfl]
    simp [mainBody,ev,evs,evArms,evElse,primEvent,lengthEvent,getEvent,orderOf,order,Value.empty,hc]
  exact returns_of_value hm

theorem completeQuad (a b c d : Nat)
    (hn : ∀ m:Nat, bigA a b c d ≠ bigB a b c d+m*m) :
    ∃ r p, Returns program (.tuple [.nat a,.nat b,.nat c,.nat d,.nat r]) (.nat 1) p := by
  let X := bigA a b c d
  let Y := bigB a b c d
  by_cases h : X<Y
  · obtain ⟨p,hp⟩ := goodReturns a b c d 0 (Or.inl h)
    exact ⟨0,p,hp⟩
  · let r := Nat.sqrt (X-Y)
    have hl : r*r≤X-Y := Nat.sqrt_le _
    have hu : X-Y<(r+1)*(r+1) := Nat.lt_succ_sqrt _
    have hne : X≠Y+r*r := hn r
    have hg : good a b c d r := by
      right
      change Y+r*r<X ∧ X<Y+(r+1)*(r+1)
      omega
    obtain ⟨p,hp⟩:=goodReturns a b c d r hg
    exact ⟨r,p,hp⟩
#print axioms goodReturns
#print axioms completeQuad
end LoomE4.Poly678
